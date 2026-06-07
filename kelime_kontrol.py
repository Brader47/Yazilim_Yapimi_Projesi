import sqlite3

def kelime_ekle(eng_word, tur_word, picture_path, samples_list):
    if not eng_word or not tur_word:
        return False, "İngilizce ve Türkçe alanlar boş bırakılamaz!"
        
    conn = sqlite3.connect("KelimeEzberleme.db")
    cursor = conn.cursor()
    
    # PDF'teki varsayılan resim yolu kuralı (C://words/yeri.jpeg)
    if not picture_path:
        picture_path = "C://words/yeri.jpeg"
        
    # Kelimeyi Words tablosuna ekle
    cursor.execute("""
    INSERT INTO Words (EngWordName, TurWordName, Picture) 
    VALUES (?, ?, ?)
    """, (eng_word, tur_word, picture_path))
    
    word_id = cursor.lastrowid
    
    # Birden çok örnek cümleyi WordSamples tablosuna tek tek ekle
    for sample in samples_list:
        if sample.strip():
            cursor.execute("""
            INSERT INTO WordSamples (WordID, Samples) 
            VALUES (?, ?)
            """, (word_id, sample.strip()))
            
    conn.commit()
    conn.close()
    return True, "Kelime ve örnek cümleler PDF isterlerine göre başarıyla eklendi!"