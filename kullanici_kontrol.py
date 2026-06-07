import sqlite3

def kayit_ol(username, password):
    if not username or not password:
        return False, "Kullanıcı adı ve şifre boş bırakılamaz!"
    try:
        conn = sqlite3.connect("KelimeEzberleme.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO Users (UserName, Password) VALUES (?, ?)", (username, password))
        conn.commit()
        conn.close()
        return True, "Kayıt başarıyla tamamlandı!"
    except sqlite3.IntegrityError:
        return False, "Bu kullanıcı adı zaten sistemde kayıtlı!"

def giris_yap(username, password):
    conn = sqlite3.connect("KelimeEzberleme.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Users WHERE UserName = ? AND Password = ?", (username, password))
    user = cursor.fetchone()
    conn.close()
    if user:
        return True, user[0]  # Giriş başarılıysa UserID döner
    return False, "Kullanıcı adı veya şifre hatalı!"

def sifre_yenile(username, new_password):
    if not username or not new_password:
        return False, "Alanlar boş bırakılamaz!"
    conn = sqlite3.connect("KelimeEzberleme.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Users WHERE UserName = ?", (username,))
    user = cursor.fetchone()
    
    if user:
        cursor.execute("UPDATE Users SET Password = ? WHERE UserName = ?", (new_password, username))
        conn.commit()
        conn.close()
        return True, "Şifreniz başarıyla güncellendi!"
    else:
        conn.close()
        return False, "Sistemde böyle bir kullanıcı bulunamadı!"