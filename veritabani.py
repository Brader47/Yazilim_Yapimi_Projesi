import sqlite3

def veritabani_kur():
    conn = sqlite3.connect("KelimeEzberleme.db")
    cursor = conn.cursor()
    
    # Kullanıcılar Tablosu (1. Story)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Users (
            UserID INTEGER PRIMARY KEY AUTOINCREMENT,
            Username TEXT UNIQUE NOT NULL,
            Password TEXT NOT NULL
        )
    """)
    
    # Kelimeler Tablosu (2. Story)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Words (
            WordID INTEGER PRIMARY KEY AUTOINCREMENT,
            EngWordName TEXT UNIQUE NOT NULL,
            TurWordName TEXT NOT NULL,
            Picture TEXT
        )
    """)
    
    # Örnek Cümleler Tablosu (2. Story)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS WordSamples (
            SampleID INTEGER PRIMARY KEY AUTOINCREMENT,
            WordID INTEGER,
            Samples TEXT,
            FOREIGN KEY(WordID) REFERENCES Words(WordID)
        )
    """)
    
    # Leitner İlerleme Tablosu (3. ve 5. Story Güncellemesi)
    # TotalCorrect ve TotalWrong sütunlarını ekledik
    try:
        cursor.execute("ALTER TABLE UserProgress ADD COLUMN TotalCorrect INTEGER DEFAULT 0")
        cursor.execute("ALTER TABLE UserProgress ADD COLUMN TotalWrong INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass # Sütunlar zaten varsa hata vermesini engelliyoruz
        
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS UserProgress (
            ProgressID INTEGER PRIMARY KEY AUTOINCREMENT,
            UserID INTEGER,
            WordID INTEGER,
            CurrentStage INTEGER DEFAULT 0,
            NextReviewDate TEXT,
            IsLearned INTEGER DEFAULT 0,
            TotalCorrect INTEGER DEFAULT 0,
            TotalWrong INTEGER DEFAULT 0,
            FOREIGN KEY(UserID) REFERENCES Users(UserID),
            FOREIGN KEY(WordID) REFERENCES Words(WordID)
        )
    """)
    
    conn.commit()
    conn.close()
    # Veritabanını zorla güncelleyen ve sütunları sıfırdan ekleyen sihirli tetikleyici
try:
    conn = sqlite3.connect("KelimeEzberleme.db")
    cursor = conn.cursor()
    cursor.execute("ALTER TABLE UserProgress ADD COLUMN TotalCorrect INTEGER DEFAULT 0")
    cursor.execute("ALTER TABLE UserProgress ADD COLUMN TotalWrong INTEGER DEFAULT 0")
    conn.commit()
    conn.close()
except sqlite3.OperationalError:
    pass # Sütunlar zaten varsa hata vermesini engeller