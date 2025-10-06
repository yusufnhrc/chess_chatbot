import json
from flask import Flask, request, jsonify, render_template, redirect, url_for, session
import unidecode
from difflib import get_close_matches

app = Flask(__name__)
app.secret_key = "gizli_anahtar"  # Kullanıcı oturumlarının çalışabilmesi için gerekli gizli anahtar

# Ana giriş ekranı - Kullanıcı adı ve şifre ile giriş yapılır
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")  # Formdan kullanıcı adını al
        password = request.form.get("password")  # Formdan şifreyi al

        # Basit kullanıcı adı-şifre kontrolü
        valid_users = {
            "admin": "admin",
            "kullanici": "admin"
        }

        if username in valid_users and valid_users[username] == password:
            return redirect(url_for("index"))  # Doğruysa sohbet ekranına yönlendir
        else:
            return "<p>Hatalı kullanıcı adı veya şifre!</p><a href='/'>Tekrar Dene</a>"

    return render_template("giris.html")  # Giriş formunu göster

# Giriş başarılıysa yönlendirilen sayfa (sohbet arayüzü burada olabilir)
@app.route("/index", methods=["GET", "POST"])
def index():
    return render_template("index.html")

# JSON veritabanını yükle - SSS ve cevapları içerir
with open("responses.json", "r", encoding="utf-8") as file:
    responses = json.load(file)

# Chat endpoint'i - Kullanıcı mesajını alır, ilgili cevabı döner
@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "").lower()  # Gelen mesaj
    normalized_message = unidecode.unidecode(user_message)  # Türkçe karakterlerden arındır

    # Daha fazla bilgi istenmişse önceki konuyla devam et
    if session.get("pending_info") and normalized_message in ["evet", "daha fazla", "devam", "evet lütfen"]:
        keyword = session.pop("pending_info")  # Bekleyen konuyu al
        info_list = responses.get(keyword, [])
        if len(info_list) > 1:
            return jsonify({"reply": info_list[1:]})  # Kalan detayları gönder
        else:
            return jsonify({"reply": ["Daha fazla bilgi bulunamadı."]})

    # İngilizce -> Türkçe eşleştirme sözlüğü
    synonyms = {
        "queen": "vezir",
        "king": "şah",
        "hello": "merhaba",
        "hi": "selam",
        "how are you": "nasılsın",
        "are you ok": "iyi misin",
        "whats up": "ne haber",
        "good morning": "günaydın",
        "good evening": "iyi akşamlar",
        "good night": "iyi geceler",
        "goodbye": "görüşürüz",
        "knight": "at",
        "bishop": "fil",
        "rook": "kale",
        "pawn": "piyon",
        "italian game": "İtalyan Açılışı",
        "sicilian defense": "Sicilian Savunması",
        "ruy lopez": "İspanyol Açılışı",
        "caro kann": "Caro-Kann",
        "french defense": "Fransız Savunması",
        "queen's gambit": "Kraliçe Gambiti",
        "dutch defense": "Hollanda Savunması",
        "nimzo indian": "Nimzo-Hint Savunması",
        "ladder mate": "Ladder Mat",
        "smothered mate": "Boğma Mat",
        "back rank mate": "Arka Rank Mat",
        "queen and king mate": "Vezir ve Şah Matı",
        "bishop and knight mate": "Fil ve At Matı",
        "castling": "rok",
        "sacrifices": "fedalar",
        "center control": "merkez_kontrolu",
        "bishop pair": "çift fil avantajı",
        "open files": "açık hatlar",
        "weak pawns": "zayıf piyonlar",
        "maneuvering plans": "manevra planları",
        "magnus carlsen": "Magnus Carlsen",
        "garry kasparov": "Garry Kasparov",
        "bobby fischer": "Bobby Fischer",
        "anatoly karpov": "Anatoly Karpov",
        "mikhail tal": "Mikhail Tal",
        "capablanca": "Jose Raul Capablanca",
        "judith polgar": "Judith Polgar",
        "1972 fischer vs spassky": "1972 Fischer vs Spassky",
        "1997 kasparov vs deep blue": "1997 Kasparov vs Deep Blue",
        "1886 first world championship": "1886 İlk Dünya Şampiyonası",
        "2000 kramnik vs kasparov": "2000 Kramnik vs Kasparov",
        "2013 carlsen vs anand": "2013 Carlsen vs Anand",
        "piece values": "taş değerleri",
        "en passant": "en passant",
        "fork": "çatal",
        "double attack": "çifte saldırı",
        "chess clocks": "satranç saatleri",
        "fide": "fide",
        "how to play": "nasıl oynanır",
        "rules": "kurallar",
        "how many pieces": "kaç taş ",
        "goal": "amaç",
        "board": "tahta",
        "first move": "ilk hamleyi",
        "pawn move": "piyon nasıl hareket eder",
        "queen move": "Vezir nasıl hareket eder",
        "backwards": "geri",
        "promotion": "piyon vezir olabilir mi",
        "castling rules": "rok nasıl",
        "promotion types": "terfi",
        "checkmate": "Şah ve Mat ",
        "stalemate": "Pat",
        "draw": "beraberlik ",
        "good opening": "iyi bir açılış",
        "how to improve": "daha iyi ",
        "how to learn": "Öğrenmenin",
        "tactic": "taktik",
        "common mistakes": "en basit hatalar",
        "what is checkmate": "Şah mat ne demektir",
        "en passant rule": "Geçerken alma",
        "pin": "Sıkıştırma",
        "tempo": "Tempo",
        "endgame": "oyun sonu",
        "rating": "derecelendirme ",
        "horse move":"at nasıl hareket eder"
    }

    # Kullanıcı mesajına en yakın kelimeyi bul
    all_keywords = list(responses.keys()) + list(synonyms.keys())
    close = get_close_matches(normalized_message, all_keywords, n=1, cutoff=0.6)

    if close:
        matched = close[0]
        matched = synonyms.get(matched, matched)  # İngilizce ise Türkçe karşılığına çevir
        infos = responses.get(matched, [])

        if isinstance(infos, list) and len(infos) > 1:
            session["pending_info"] = matched  # Daha fazla bilgi istenirse kullanılacak
            return jsonify({"reply": [infos[0], "Daha fazla bilgi ister misin? (evet/hayır)"]})
        elif infos:
            return jsonify({"reply": infos if isinstance(infos, list) else [infos]})

    # Anlamadıysa varsayılan cevap
    return jsonify({"reply": ["Üzgünüm. Seni anlayamadım."]})

# Oturumu kapatma - Login sayfasına yönlendir
@app.route('/logout')
def logout():
    # Gerekirse session.clear() de eklenebilir
    return redirect(url_for('login'))

# Uygulamayı çalıştır
if __name__ == "__main__":
    app.run(debug=True)
