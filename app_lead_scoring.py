import os
import sys
import io
import json
import re
import argparse
from dotenv import load_dotenv

# Đảm bảo in tiếng Việt chuẩn trên Windows Console
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Load file môi trường .env
load_dotenv()

# --- THÔNG TIN THƯ VIỆN GOOGLE ---
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# --- PHẠM VI TRUY CẬP GOOGLE SHEETS ---
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

# --- ĐƯỜNG DẪN CẤU HÌNH THÔNG MINH ---
def find_file(filename):
    """Tìm file ở thư mục hiện tại, nếu không thấy tìm ở d:\\DEMO."""
    if os.path.exists(filename):
        return filename
    demo_path = os.path.join(r"d:\DEMO", filename)
    if os.path.exists(demo_path):
        return demo_path
    return None

CREDENTIALS_FILE = find_file('credentials.json')
TOKEN_FILE = find_file('token.json') or 'token.json'
SKILL_FILE = find_file('lead_scoring_skill.md')

# --- CONFIG MẶC ĐỊNH ---
DEFAULT_SPREADSHEET_ID = os.getenv("SPREADSHEET_ID", "1KBrAVEks4qIVKt4wVnvwqkTd6yvRDPRhx77uz32_5z4")

def col_to_letter(n):
    """Chuyển đổi chỉ số cột 0-based thành chữ cái (A, B, C, ... AA, AB, ...)."""
    string = ""
    while n >= 0:
        n, remainder = divmod(n, 26)
        string = chr(65 + remainder) + string
        n -= 1
    return string

def get_sheets_service():
    """Xác thực OAuth 2.0 và trả về Google Sheets Service."""
    creds = None
    if TOKEN_FILE and os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_FILE or not os.path.exists(CREDENTIALS_FILE):
                print("❌ LỖI: Không tìm thấy file 'credentials.json'.")
                print("👉 Vui lòng tạo credentials trong Google Cloud Console hoặc đặt file credentials.json tại thư mục hiện tại hoặc d:\\DEMO.")
                sys.exit(1)
            
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Lưu token cho lần sau sử dụng
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
            
    return build('sheets', 'v4', credentials=creds)

def load_skill_file():
    """Đọc nội dung file lead_scoring_skill.md để làm hướng dẫn hệ thống cho LLM."""
    if not SKILL_FILE or not os.path.exists(SKILL_FILE):
        print("⚠️ CẢNH BÁO: Không tìm thấy file 'lead_scoring_skill.md'. Sử dụng luật mặc định tích hợp sẵn.")
        return """
        Cộng 50 điểm nếu có ngân sách lớn >= 20 tỷ, biệt thự, penthouse, shophouse, hoặc ở Quận 1, Phú Mỹ Hưng, Vinhomes.
        Trừ 50 điểm nếu không có nhu cầu, nhầm số, spam quảng cáo bảo hiểm vay vốn, hoặc liên lạc lỗi thuê bao.
        Từ 0 đến 10 điểm nếu tầm trung (3-10 tỷ), cần vay ngân hàng, hoặc cần tư vấn pháp lý/vị trí.
        """
    with open(SKILL_FILE, 'r', encoding='utf-8') as f:
        return f.read()

def init_llm():
    """Khởi tạo và cấu hình Client LLM dựa trên biến môi trường."""
    gemini_key = os.getenv("GEMINI_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    
    if gemini_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            print("🤖 Đã kết nối với hệ thống Google Gemini API.")
            return "gemini", genai
        except ImportError:
            print("❌ LỖI: Thiếu thư viện 'google-generativeai'. Vui lòng chạy: pip install google-generativeai")
            sys.exit(1)
            
    elif openai_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=openai_key)
            print("🤖 Đã kết nối với hệ thống OpenAI GPT API.")
            return "openai", client
        except ImportError:
            print("❌ LỖI: Thiếu thư viện 'openai'. Vui lòng chạy: pip install openai")
            sys.exit(1)
            
    else:
        print("❌ LỖI: Không tìm thấy API Key của Gemini hoặc OpenAI.")
        print("👉 Vui lòng khai báo GEMINI_API_KEY hoặc OPENAI_API_KEY trong file .env hoặc biến môi trường.")
        sys.exit(1)

def call_llm_to_score(client_type, client_obj, description, skill_content):
    """Gửi mô tả nhu cầu lên LLM và trích xuất điểm số dưới dạng JSON."""
    system_prompt = f"""
Bạn là chuyên gia trí tuệ nhân tạo chuyên phân tích và chấm điểm khách hàng tiềm năng (Lead Scoring AI Agent) trong lĩnh vực Bất động sản.
Nhiệm vụ của bạn là đánh giá nhu cầu khách hàng theo các tiêu chí chuyên biệt trong tài liệu tiêu chuẩn sau:

--- BÀI HỌC KỸ NĂNG CHẤM ĐIỂM (LEAD SCORING SKILL) ---
{skill_content}
------------------------------------------------------

Hãy đọc mô tả nhu cầu khách hàng và thực hiện chấm điểm chính xác theo quy định của tài liệu.
Mô tả nhu cầu khách hàng cần chấm điểm: "{description}"

Yêu cầu định dạng đầu ra:
Bạn chỉ được phép trả về duy nhất 1 chuỗi JSON hợp lệ (không chứa block markdown ```json hay bất kỳ chữ nào khác ngoài JSON), cấu trúc như sau:
{{
  "diem_so": <số_điểm_sau_khi_tổng_hợp>,
  "phan_loai": "<VIP / Tiềm năng / Trung bình / Rác>",
  "ly_do": "<giải thích cụ thể, ngắn gọn, chỉ ra từ khóa/ngữ cảnh đã khớp ở tài liệu chuẩn để cộng/trừ điểm>"
}}
"""

    if client_type == "gemini":
        try:
            # Sử dụng model gemini-1.5-flash tối ưu tốt nhất cho văn bản
            model = client_obj.GenerativeModel(
                model_name='gemini-1.5-flash',
                generation_config={"response_mime_type": "application/json"}
            )
            response = model.generate_content(system_prompt)
            response_text = response.text.strip()
        except Exception as e:
            print(f"⚠️ Lỗi kết nối Gemini API: {e}. Thử kết nối lại...")
            return None
    else: # openai
        try:
            response = client_obj.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a precise JSON response generator. Do not include markdown blocks."},
                    {"role": "user", "content": system_prompt}
                ],
                response_format={"type": "json_object"}
            )
            response_text = response.choices[0].message.content.strip()
        except Exception as e:
            print(f"⚠️ Lỗi kết nối OpenAI API: {e}.")
            return None

    # Parsing JSON an toàn sử dụng Regex trích xuất dấu ngoặc nhọn
    try:
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group(0))
            return data
        else:
            data = json.loads(response_text)
            return data
    except Exception as e:
        print(f"⚠️ Lỗi parse JSON kết quả từ AI: '{response_text}'. Chi tiết: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Chương trình AI Lead Scoring Bất Động Sản tự động hóa.")
    parser.add_argument("--sheet-id", default=DEFAULT_SPREADSHEET_ID, help="ID của Google Sheet cần xử lý")
    parser.add_argument("--force", "-f", action="store_true", help="Quét lại tất cả các dòng, kể cả dòng đã chấm điểm")
    args = parser.parse_args()

    spreadsheet_id = args.sheet_id
    force_rescore = args.force

    print("=========================================================================")
    print("🚀 ĐANG KHỞI ĐỘNG HỆ THỐNG AI LEAD SCORING - CHẤM ĐIỂM KHÁCH HÀNG BĐS")
    print("=========================================================================")

    # 1. Khởi tạo LLM
    api_type, llm_client = init_llm()
    skill_content = load_skill_file()

    # 2. Kết nối Google Sheets
    print("🔄 Đang xác thực với Google Sheets API...")
    try:
        service = get_sheets_service()
        sheet = service.spreadsheets()
        
        # Lấy thông tin metadata để xác định tên Sheet đầu tiên
        sheet_metadata = sheet.get(spreadsheetId=spreadsheet_id).execute()
        sheet_name = sheet_metadata['sheets'][0]['properties']['title']
        print(f"📂 Đã kết nối thành công tới Sheet: [{sheet_metadata['properties']['title']}]")
        print(f"📄 Tên trang tính hoạt động: [{sheet_name}]")
        
        # 3. Đọc dữ liệu
        result = sheet.values().get(
            spreadsheetId=spreadsheet_id,
            range=f"'{sheet_name}'!A:Z"
        ).execute()
        rows = result.get('values', [])
        
        if not rows:
            print("📭 Google Sheet đang trống rỗng. Không tìm thấy hàng dữ liệu nào.")
            return

        header = rows[0]
        data_rows = rows[1:]

        # Chuẩn hóa header và định vị chỉ số các cột
        # Chuyển đổi về chữ thường và xóa khoảng trắng để so khớp
        header_lower = [h.lower().strip() for h in header]

        # Định vị các cột đầu vào quan trọng
        col_indices = {
            'id': header_lower.index('id') if 'id' in header_lower else 0,
            'ten_khach': header_lower.index('ten_khach') if 'ten_khach' in header_lower else 1,
            'sdt': header_lower.index('sdt') if 'sdt' in header_lower else 2,
            'nhu_cau_mo_ta': header_lower.index('nhu_cau_mo_ta') if 'nhu_cau_mo_ta' in header_lower else 3
        }

        # Kiểm tra và tự động khởi tạo các cột đầu ra nếu chưa có
        output_cols = {
            'diem_so': 'diem_so',
            'phan_loai': 'phan_loai',
            'ly_do': 'ly_do'
        }
        
        updates_needed = False
        new_cols_to_add = []

        for key, name in output_cols.items():
            if name not in header_lower:
                new_col_idx = len(header)
                header.append(name)
                header_lower.append(name)
                col_indices[key] = new_col_idx
                new_cols_to_add.append((new_col_idx, name))
                updates_needed = True
            else:
                col_indices[key] = header_lower.index(name)

        if updates_needed:
            print("🆕 Khởi tạo các cột kết quả mới trên Google Sheet...")
            for idx, name in new_cols_to_add:
                col_letter = col_to_letter(idx)
                sheet.values().update(
                    spreadsheetId=spreadsheet_id,
                    range=f"'{sheet_name}'!{col_letter}1",
                    valueInputOption='RAW',
                    body={'values': [[name]]}
                ).execute()
                print(f"   -> Đã thêm cột [{name}] tại cột {col_letter}")

        # 4. Quá trình xử lý chấm điểm hàng loạt
        total_leads = len(data_rows)
        print(f"📊 Tìm thấy {total_leads} dòng khách hàng cần phân tích.")
        print("-------------------------------------------------------------------------")

        stats = {"VIP": 0, "Tiềm năng": 0, "Trung bình": 0, "Rác": 0}
        scored_count = 0

        # Lặp qua từng dòng dữ liệu khách hàng
        for i, row in enumerate(data_rows):
            row_num = i + 2 # Hàng thực tế trên Google Sheets (1-based, dòng 1 là tiêu đề)
            
            # Điền đầy dòng nếu dữ liệu bị ngắn hơn số cột header
            while len(row) < len(header):
                row.append('')

            lead_id = row[col_indices['id']] if col_indices['id'] < len(row) else f"Row-{row_num}"
            name = row[col_indices['ten_khach']] if col_indices['ten_khach'] < len(row) else "Ẩn danh"
            sdt = row[col_indices['sdt']] if col_indices['sdt'] < len(row) else ""
            desc = row[col_indices['nhu_cau_mo_ta']] if col_indices['nhu_cau_mo_ta'] < len(row) else ""

            current_score = row[col_indices['diem_so']]
            current_class = row[col_indices['phan_loai']]

            # Kiểm tra xem dòng đã được chấm điểm chưa
            if not force_rescore and current_score != '' and current_class != '':
                print(f"⏭️ Bỏ qua dòng {row_num} (ID: {lead_id} - {name}) đã được chấm điểm trước đó.")
                if current_class in stats:
                    stats[current_class] += 1
                continue

            print(f"🔄 Đang chấm điểm dòng {row_num}/{total_leads + 1} (ID: {lead_id} - {name})...")
            
            # Xử lý nhanh trường hợp không có mô tả nhu cầu
            if not desc.strip():
                score_res = {
                    "diem_so": -50,
                    "phan_loai": "Rác",
                    "ly_do": "Khách hàng không cung cấp thông tin mô tả nhu cầu (-50 điểm: Không có nhu cầu thực tế)."
                }
            else:
                score_res = call_llm_to_score(api_type, llm_client, desc, skill_content)

            if score_res is None:
                print(f"❌ Không thể chấm điểm dòng {row_num} do lỗi AI API. Bỏ qua dòng này.")
                continue

            diem = score_res.get("diem_so", 0)
            hạng = score_res.get("phan_loai", "Trung bình")
            ly_do = score_res.get("ly_do", "")

            # Tránh ghi đè các hạng nằm ngoài bộ quy chuẩn
            if hạng not in stats:
                hạng = "Trung bình"

            stats[hạng] += 1
            scored_count += 1

            # Ghi kết quả ngược lại Google Sheet
            # Sử dụng Batch update hoặc update dải cột E:G (diem_so, phan_loai, ly_do)
            # Tìm dải cột để cập nhật
            min_col_idx = min(col_indices['diem_so'], col_indices['phan_loai'], col_indices['ly_do'])
            max_col_idx = max(col_indices['diem_so'], col_indices['phan_loai'], col_indices['ly_do'])
            
            range_to_update = f"'{sheet_name}'!{col_to_letter(min_col_idx)}{row_num}:{col_to_letter(max_col_idx)}{row_num}"
            
            # Tạo list update tương ứng thứ tự cột
            update_row = [''] * (max_col_idx - min_col_idx + 1)
            update_row[col_indices['diem_so'] - min_col_idx] = diem
            update_row[col_indices['phan_loai'] - min_col_idx] = hạng
            update_row[col_indices['ly_do'] - min_col_idx] = ly_do

            sheet.values().update(
                spreadsheetId=spreadsheet_id,
                range=range_to_update,
                valueInputOption='USER_ENTERED',
                body={'values': [update_row]}
            ).execute()

            # In kết quả chi tiết ra màn hình
            emoji_rank = "💎" if hạng == "VIP" else "⭐️" if hạng == "Tiềm năng" else "👤" if hạng == "Trung bình" else "🗑️"
            print(f"   -> Kết quả: {emoji_rank} [{hạng}] | Điểm: {diem} đ")
            print(f"   -> Lý do: {ly_do}")
            print("-" * 75)

        print("\n=========================================================================")
        print("🎉 HOÀN THÀNH QUÁ TRÌNH PHÂN TÍCH VÀ CHẤM ĐIỂM HÀNG LOẠT!")
        print("=========================================================================")
        print(f"✅ Đã phân tích mới/quét lại thành công: {scored_count} dòng.")
        print(f"📊 Báo cáo phân bố tổng số Lead hiện tại:")
        print(f"   💎 VIP        : {stats['VIP']} khách hàng")
        print(f"   ⭐️ Tiềm năng  : {stats['Tiềm năng']} khách hàng")
        print(f"   👤 Trung bình : {stats['Trung bình']} khách hàng")
        print(f"   🗑️ Rác / Loại : {stats['Rác']} khách hàng")
        print("=========================================================================")

    except HttpError as err:
        print(f"❌ Lỗi kết nối Google Sheets API: {err}")
    except Exception as e:
        print(f"❌ Lỗi hệ thống: {e}")

if __name__ == "__main__":
    main()
