from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import os

app = Flask(__name__)
CORS(app)

# Файл для записи чатов - ИЗМЕНЕН ПУТЬ
CHAT_FOLDER = r"C:\Users\Admin\Documents\chatNew\serverChat"

# Создаем папку, если её нет
os.makedirs(CHAT_FOLDER, exist_ok=True)

def get_chat_file_path(server_id):
    safe_server_id = "".join(c for c in server_id if c.isalnum() or c in "._-")
    if not safe_server_id:
        safe_server_id = "default"
    return os.path.join(CHAT_FOLDER, f"{safe_server_id}.txt")

def write_to_chat_file(server_id, username, message):
    try:
        file_path = get_chat_file_path(server_id)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_line = f"[{timestamp}] {username}: {message}\n"
        
        with open(file_path, "a", encoding="utf-8") as f:
            f.write(log_line)
        
        print(f"[ФАЙЛ] Записано: {log_line.strip()}")
    except Exception as e:
        print(f"[ОШИБКА] Не удалось записать в файл: {e}")

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    username = data.get('username', 'Unknown')
    message = data.get('message', '')
    server_id = data.get('serverID', '')

    print(f"[ЧАТ] {username}: {message}")
    
    write_to_chat_file(server_id, username, message)
    
    return f"{username}: {message}", 200, {'Content-Type': 'text/plain'}

@app.route('/chat/history', methods=['GET'])
def chat_history():
    server_id = request.args.get('serverID', '')
    file_path = get_chat_file_path(server_id)
    
    try:
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            return content, 200, {'Content-Type': 'text/plain'}
        else:
            return "Файл с чатами пока пуст", 200, {'Content-Type': 'text/plain'}
    except Exception as e:
        return f"Ошибка чтения файла: {e}", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)