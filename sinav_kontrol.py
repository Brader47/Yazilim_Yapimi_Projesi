import sqlite3
from datetime import datetime, timedelta

def test_icin_kelimeleri_getir(user_id, limit=10):
    """3. Story: Sadece süresi gelen veya hiç başlanmamış kelimeler"""
    conn = sqlite3.connect("KelimeEzberleme.db")
    cursor = conn.cursor()
    simdi = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    query = """
        SELECT w.WordID, w.EngWordName, w.TurWordName, w.Picture 
        FROM Words w
        LEFT JOIN UserProgress up ON w.WordID = up.WordID AND up.UserID = ?
        WHERE (up.IsLearned IS NULL OR up.IsLearned = 0)
          AND (up.NextReviewDate IS NULL OR up.NextReviewDate <= ?)
        LIMIT ?
    """
    cursor.execute(query, (user_id, simdi, limit))
    kelimeler = cursor.fetchall()
    test_sorulari = []
    
    for k in kelimeler:
        word_id, eng, tur, pic = k
        
        cursor.execute("SELECT TurWordName FROM Words WHERE WordID != ? ORDER BY RANDOM() LIMIT 3", (word_id,))
        yanlislar = [row[0] for row in cursor.fetchall()]
        
        cursor.execute("SELECT Samples FROM WordSamples WHERE WordID = ?", (word_id,))
        cumleler = [row[0] for row in cursor.fetchall()]
        
        test_sorulari.append({
            "WordID": word_id,
            "EngWord": eng,
            "CorrectTur": tur,
            "Picture": pic,
            "WrongTur": yanlislar,
            "Samples": cumleler
        })
        
    conn.close()
    return test_sorulari

def cevabi_isle(user_id, word_id, dogru_mu):
    """3. Story: Leitner algoritması ve istatistik log kaydı"""
    conn = sqlite3.connect("KelimeEzberleme.db")
    cursor = conn.cursor()
    
    cursor.execute("SELECT CurrentStage FROM UserProgress WHERE UserID = ? AND WordID = ?", (user_id, word_id))
    row = cursor.fetchone()
    
    gun_farklari = {0: 1, 1: 7, 2: 30, 3: 90, 4: 180, 5: 365}
    simdi = datetime.now()

    if row is None:
        if dogru_mu:
            next_date = (simdi + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute("""
                INSERT INTO UserProgress (UserID, WordID, CurrentStage, NextReviewDate, IsLearned, TotalCorrect, TotalWrong) 
                VALUES (?, ?, 1, ?, 0, 1, 0)
            """, (user_id, word_id, next_date))
        else:
            cursor.execute("""
                INSERT INTO UserProgress (UserID, WordID, CurrentStage, NextReviewDate, IsLearned, TotalCorrect, TotalWrong) 
                VALUES (?, ?, 0, NULL, 0, 0, 1)
            """, (user_id, word_id))
    else:
        current_stage = row[0]
        if dogru_mu:
            new_stage = current_stage + 1
            if new_stage >= 6:
                cursor.execute("""
                    UPDATE UserProgress 
                    SET CurrentStage = 6, IsLearned = 1, NextReviewDate = NULL, TotalCorrect = TotalCorrect + 1 
                    WHERE UserID = ? AND WordID = ?
                """, (user_id, word_id))
            else:
                eklenecek_gun = gun_farklari.get(current_stage, 1)
                next_date = (simdi + timedelta(days=eklenecek_gun)).strftime("%Y-%m-%d %H:%M:%S")
                cursor.execute("""
                    UPDATE UserProgress 
                    SET CurrentStage = ?, NextReviewDate = ?, TotalCorrect = TotalCorrect + 1 
                    WHERE UserID = ? AND WordID = ?
                """, (new_stage, next_date, user_id, word_id))
        else:
            cursor.execute("""
                UPDATE UserProgress 
                SET CurrentStage = 0, NextReviewDate = NULL, IsLearned = 0, TotalWrong = TotalWrong + 1 
                WHERE UserID = ? AND WordID = ?
            """, (user_id, word_id))
            
    conn.commit()
    conn.close()

def analiz_verilerini_getir(user_id):
    """5. Story: Kullanıcının toplam başarı yüzdesini hesaplar (Hatasız Sürüm)"""
    conn = sqlite3.connect("KelimeEzberleme.db")
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT SUM(TotalCorrect), SUM(TotalWrong), COUNT(WordID), SUM(IsLearned)
        FROM UserProgress 
        WHERE UserID = ?
    """, (user_id,))
    
    res = cursor.fetchone()
    conn.close()
    
    if not res or res[0] is None:
        return {"dogru": 0, "yanlis": 0, "toplam_kelime": 0, "ezberlenen": 0, "yuzde": 0}
        
    dogru, yanlis, toplam_kelime, ezberlenen = res
    toplam_cevap = dogru + yanlis
    yuzde = (dogru / toplam_cevap) * 100 if toplam_cevap > 0 else 0
    
    return {
        "dogru": dogru,
        "yanlis": yanlis,
        "toplam_kelime": toplam_kelime,
        "ezberlenen": ezberlenen,
        "yuzde": round(yuzde, 2)
    }