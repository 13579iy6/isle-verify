from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import hashlib

app = Flask(__name__)
CORS(app)

LOGIN_URL = "https://thecurseddinosaurisle.com/api/v1/users/login_by_password"
DEVICE_NUMBER = "f981f19c0c4097cb"
BASE_HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": "CursedIsle/++UE4+Release-4.27-CL-0 Android/16",
    "Accept": "*/*"
}

def pwd_encrypt(pwd):
    h = hashlib.sha1()
    h.update(pwd.encode("utf-8"))
    return h.hexdigest()

@app.route('/verify', methods=['POST'])
def verify():
    req_data = request.get_json()
    account = req_data.get('account', '')
    password = req_data.get('password', '')

    if not account or not password:
        return jsonify({"code": 0, "msg": "请输入账号和密码"}), 400

    try:
        payload = {
            "login": account,
            "password": pwd_encrypt(password),
            "device_number": DEVICE_NUMBER
        }
        resp = requests.post(
            LOGIN_URL,
            json=payload,
            headers=BASE_HEADERS,
            timeout=15
        )
        result = resp.json()

        if "user_auth_token" in result:
            return jsonify({
                "success": True,
                "msg": "账号密码正确",
                "ban": result.get("ban_status", False),
                "level": result.get("level", "未获取"),
                "soft": result.get("currency_soft", 0),
                "hard": result.get("currency_hard", 0)
            })
        else:
            return jsonify({
                "success": False,
                "msg": result.get("message", "账号密码错误")
            })

    except Exception as e:
        return jsonify({"success": False, "msg": f"请求失败：{str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
