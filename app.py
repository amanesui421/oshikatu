import os
from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)
# Render上のHTMLやローカルのHTMLからのアクセスを許可
CORS(app)

@app.route('/search/<keyword>')
def search_mercari(keyword):
    # 並び替え設定
    # sort=price_asc : 安い順
    # status=on_sale : 販売中のみ
    # shipping_payer_id=2 : 送料込み（出品者負担）のみに絞り込み（より親切！）
    url = f"https://jp.mercari.com/search?keyword={keyword}&status=on_sale&sort=price_asc&shipping_payer_id=2"
    
    # ブラウザからのアクセスに見せかけるためのヘッダー
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36",
        "Accept-Language": "ja,en-US;q=0.9,en;q=0.8"
    }
    
    try:
        # メルカリにリクエストを送信
        res = requests.get(url, headers=headers, timeout=10)
        res.raise_for_status()
        
        soup = BeautifulSoup(res.text, 'html.parser')
        
        items = []
        # メルカリのサムネイル要素を抽出（最大20件）
        # ※メルカリのHTML構造が変わった場合、ここを修正する必要があります
        for item in soup.select('mer-item-thumbnail')[:20]:
            name = item.get('item-name', '商品名なし')
            price = item.get('price', '0')
            img = item.get('src', '')
            
            # 必要なデータが揃っている場合のみリストに追加
            if img:
                items.append({
                    'name': name,
                    'price': f"{int(price):,}", # 3桁カンマ区切りにする (例: 1,500)
                    'img': img
                })
                
        return jsonify(items)

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": "データの取得に失敗しました"}), 500

# Renderなどの本番環境でポート番号を正しく割り当てるための設定
if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)