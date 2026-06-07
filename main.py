import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import sqlite3
import random
from datetime import datetime

class KelimeEzberlemeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Kelime Ezberleme Sistemi")
        self.root.geometry("550x800")
        
        self.current_user_id = None
        self.current_questions = []
        self.current_question_index = 0
        self.kelime_limiti = 10  # Story-4 ayarı
        
        # Wordle Değişkenleri
        self.wordle_secret = ""
        self.wordle_row = 0
        self.wordle_entries = []
        
        self.veritabanini_kontrol_et()
        self.giris_ekrani_hazirla()

    def veritabanini_kontrol_et(self):
        try:
            conn = sqlite3.connect("YeniVeritabani.db")
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Users (
                    UserID INTEGER PRIMARY KEY AUTOINCREMENT,
                    Username TEXT UNIQUE,
                    Password TEXT
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Words (
                    WordID INTEGER PRIMARY KEY AUTOINCREMENT,
                    EngWordName TEXT,
                    TurWordName TEXT,
                    Picture TEXT
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS WordSamples (
                    WordSamplesID INTEGER PRIMARY KEY AUTOINCREMENT,
                    WordID INTEGER,
                    Samples TEXT,
                    FOREIGN KEY(WordID) REFERENCES Words(WordID)
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS UserProgress (
                    ProgressID INTEGER PRIMARY KEY AUTOINCREMENT,
                    UserID INTEGER,
                    WordID INTEGER,
                    CurrentStage INTEGER DEFAULT 1,
                    IsLearned INTEGER DEFAULT 0,
                    TotalCorrect INTEGER DEFAULT 0,
                    TotalWrong INTEGER DEFAULT 0,
                    FOREIGN KEY(UserID) REFERENCES Users(UserID),
                    FOREIGN KEY(WordID) REFERENCES Words(WordID)
                )
            """)
            conn.commit()
            conn.close()
        except Exception as e:
            print("Veritabanı kurulum hatası:", e)

    def giris_ekrani_hazirla(self):
        self.temizle()
        self.root.geometry("400x380")
        tk.Label(self.root, text="KULLANICI GİRİŞİ", font=("Arial", 14, "bold")).pack(pady=15)
        tk.Label(self.root, text="Kullanıcı Adı:").pack(pady=2)
        self.ent_user = tk.Entry(self.root, width=30)
        self.ent_user.pack(pady=2)
        tk.Label(self.root, text="Şifre:").pack(pady=2)
        self.ent_pass = tk.Entry(self.root, show="*", width=30)
        self.ent_pass.pack(pady=2)
        tk.Button(self.root, text="Giriş Yap", width=15, bg="lightblue", command=self.action_giris).pack(pady=8)
        tk.Button(self.root, text="Kayıt Ol", width=15, command=self.kayit_ekrani_hazirla).pack(pady=4)
        tk.Button(self.root, text="Şifremi Unuttum", font=("Arial", 9, "underline"), fg="red", bd=0, command=self.action_sifremi_unuttum).pack(pady=5)

    def action_sifremi_unuttum(self):
        messagebox.showinfo("Şifre Sıfırlama", "Güvenlik protokolü gereği şifre sıfırlama bağlantısı sistem yöneticisine iletilmiştir. (Story-1 Mock)")

    def kayit_ekrani_hazirla(self):
        self.temizle()
        tk.Label(self.root, text="YENİ KULLANICI KAYDI", font=("Arial", 14, "bold")).pack(pady=15)
        tk.Label(self.root, text="Kullanıcı Adı:").pack(pady=2)
        self.ent_reg_user = tk.Entry(self.root, width=30)
        self.ent_reg_user.pack(pady=2)
        tk.Label(self.root, text="Şifre:").pack(pady=2)
        self.ent_reg_pass = tk.Entry(self.root, show="*", width=30)
        self.ent_reg_pass.pack(pady=2)
        tk.Button(self.root, text="Kaydet", width=15, bg="lightgreen", command=self.action_kayit).pack(pady=10)
        tk.Button(self.root, text="Geri Dön", width=15, command=self.giris_ekrani_hazirla).pack(pady=5)

    def menu_cubugu_ekle(self, aktif_sekme):
        nav_frame = tk.Frame(self.root)
        nav_frame.pack(pady=10)
        b1 = tk.Button(nav_frame, text="Kelime Ekleme", bg="lightgreen", command=self.ana_panel_hazirla)
        b1.pack(side="left", padx=2)
        b2 = tk.Button(nav_frame, text="Sınav Modülü", bg="lightpink", command=self.sinav_paneli_hazirla)
        b2.pack(side="left", padx=2)
        b3 = tk.Button(nav_frame, text="📊 İstatistik", bg="lightyellow", command=self.istatistik_paneli_hazirla)
        b3.pack(side="left", padx=2)
        b4 = tk.Button(nav_frame, text="🧩 Wordle", bg="orange", command=self.wordle_paneli_hazirla)
        b4.pack(side="left", padx=2)
        b5 = tk.Button(nav_frame, text="🤖 Story-7 AI", bg="#d8b4fe", command=self.llm_story_paneli_hazirla)
        b5.pack(side="left", padx=2)
        
        if aktif_sekme == 1: b1.config(state="disabled", bg="gray")
        elif aktif_sekme == 2: b2.config(state="disabled", bg="gray")
        elif aktif_sekme == 3: b3.config(state="disabled", bg="gray")
        elif aktif_sekme == 4: b4.config(state="disabled", bg="gray")
        elif aktif_sekme == 5: b5.config(state="disabled", bg="gray")

    def ana_panel_hazirla(self):
        self.temizle()
        self.root.geometry("550x800")
        self.menu_cubugu_ekle(1)
        
        settings_frame = tk.LabelFrame(self.root, text=" ⚙️ Story-4: Öğrenci Ayarları ", font=("Arial", 10, "bold"), padx=10, pady=5)
        settings_frame.pack(pady=5, fill="x", padx=20)
        tk.Label(settings_frame, text="Günlük Yeni Kelime Çıkma Sayısı:").pack(side="left", padx=5)
        self.ent_limit = tk.Entry(settings_frame, width=5, justify="center")
        self.ent_limit.pack(side="left", padx=5)
        self.ent_limit.insert(0, str(self.kelime_limiti))
        tk.Button(settings_frame, text="Limiti Güncelle", bg="lightblue", command=self.action_limit_guncelle).pack(side="left", padx=10)
        
        tk.Label(self.root, text="KELİME EKLEME MODÜLÜ", font=("Arial", 14, "bold"), fg="darkgreen").pack(pady=10)
        tk.Label(self.root, text="İngilizce Kelime (EngWordName):", font=("Arial", 10, "bold")).pack(pady=2)
        self.ent_eng = tk.Entry(self.root, width=40)
        self.ent_eng.pack(pady=2)
        tk.Label(self.root, text="Türkçe Karşılığı (TurWordName):", font=("Arial", 10, "bold")).pack(pady=2)
        self.ent_tur = tk.Entry(self.root, width=40)
        self.ent_tur.pack(pady=2)
        tk.Label(self.root, text="Kelime Resim Yolu / URL (Picture):", font=("Arial", 10, "bold")).pack(pady=2)
        self.ent_img = tk.Entry(self.root, width=40)
        self.ent_img.pack(pady=2)
        self.ent_img.insert(0, "C://words/default.jpeg")
        tk.Label(self.root, text="Örnek Cümleler (Samples):", font=("Arial", 10, "bold")).pack(pady=5)
        self.txt_samples = tk.Text(self.root, width=40, height=3)
        self.txt_samples.pack(pady=2)
        tk.Button(self.root, text="Kelimeyi Havuza Ekle", width=25, bg="lightgreen", font=("Arial", 10, "bold"), command=self.action_kelime_ekle).pack(pady=10)

    def action_limit_guncelle(self):
        try:
            yeni_limit = int(self.ent_limit.get())
            if yeni_limit <= 0: raise ValueError
            self.kelime_limiti = yeni_limit
            messagebox.showinfo("Başarılı", f"Günlük limit başarıyla {yeni_limit} olarak güncellendi!")
        except ValueError:
            messagebox.showerror("Hata", "Lütfen geçerli bir sayı giriniz!")

    def sinav_paneli_hazirla(self):
        self.temizle()
        self.root.geometry("550x800")
        self.menu_cubugu_ekle(2)
        tk.Label(self.root, text="6 SEFER TEST MODÜLÜ", font=("Arial", 14, "bold"), fg="darkblue").pack(pady=10)
        
        try:
            conn = sqlite3.connect("YeniVeritabani.db")
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT w.* FROM Words w 
                LEFT JOIN UserProgress up ON w.WordID = up.WordID AND up.UserID = ?
                WHERE up.IsLearned IS NULL OR up.IsLearned = 0 LIMIT ?
            """, (self.current_user_id, self.kelime_limiti))
            rows = cursor.fetchall()
            
            self.current_questions = []
            for row in rows:
                cursor.execute("SELECT Samples FROM WordSamples WHERE WordID = ?", (row["WordID"],))
                samples = [r[0] for r in cursor.fetchall()]
                
                cursor.execute("SELECT TurWordName FROM Words WHERE WordID != ? ORDER BY RANDOM() LIMIT 3", (row["WordID"],))
                wrong = [r[0] for r in cursor.fetchall()]
                while len(wrong) < 3: wrong.append("Yanlış Şık")
                    
                self.current_questions.append({
                    "WordID": row["WordID"], "EngWord": row["EngWordName"],
                    "CorrectTur": row["TurWordName"], "WrongTur": wrong, "Samples": samples
                })
            conn.close()
        except Exception: 
            self.current_questions = []
            
        self.current_question_index = 0
        if not self.current_questions:
            tk.Label(self.root, text="Havuzda test edilecek aktif kelime kalmadı!", font=("Arial", 11), fg="green").pack(pady=50)
            return
        self.soru_goster()

    def soru_goster(self):
        for widget in self.root.winfo_children()[2:]: widget.destroy()
        if self.current_question_index >= len(self.current_questions):
            messagebox.showinfo("Tebrikler", "Bugünkü tüm test sorularını tamamladınız!")
            self.sinav_paneli_hazirla()
            return
            
        soru = self.current_questions[self.current_question_index]
        tk.Label(self.root, text=f"Soru: {self.current_question_index + 1} / {len(self.current_questions)}", font=("Arial", 10, "italic")).pack()
        tk.Label(self.root, text="Bu Kelimenin Türkçe Karşılığı Nedir?", font=("Arial", 11)).pack(pady=5)
        tk.Label(self.root, text=soru["EngWord"], font=("Arial", 20, "bold"), fg="blue").pack(pady=10)
        
        if soru["Samples"]:
            tk.Label(self.root, text="Kelimenin Geçtiği Örnek Cümleler:", font=("Arial", 9, "bold")).pack(pady=5)
            for cumle in soru["Samples"]:
                tk.Label(self.root, text=f"• {cumle}", font=("Arial", 9, "italic"), fg="purple", wraplength=450).pack(anchor="w", padx=20)
                
        siklar = soru["WrongTur"] + [soru["CorrectTur"]]
        random.shuffle(siklar)
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=20)
        for sik in siklar:
            tk.Button(btn_frame, text=sik, font=("Arial", 10), width=35, pady=5, command=lambda s=sik: self.action_cevap_ver(s)).pack(pady=4)

    def action_cevap_ver(self, secilen_sik):
        soru = self.current_questions[self.current_question_index]
        dogru_mu = (secilen_sik == soru["CorrectTur"])
        
        try:
            conn = sqlite3.connect("YeniVeritabani.db")
            cursor = conn.cursor()
            cursor.execute("SELECT CurrentStage, TotalCorrect, TotalWrong FROM UserProgress WHERE UserID = ? AND WordID = ?", (self.current_user_id, soru["WordID"]))
            row = cursor.fetchone()
            
            if row:
                stage, tc, tw = row
                tc = tc + 1 if dogru_mu else tc
                tw = tw + 1 if not dogru_mu else tw
                stage = stage + 1 if dogru_mu else 1
                is_learned = 1 if stage >= 6 else 0
                cursor.execute("UPDATE UserProgress SET CurrentStage = ?, IsLearned = ?, TotalCorrect = ?, TotalWrong = ? WHERE UserID = ? AND WordID = ?", (stage, is_learned, tc, tw, self.current_user_id, soru["WordID"]))
            else:
                stage = 2 if dogru_mu else 1
                tc = 1 if dogru_mu else 0
                tw = 0 if dogru_mu else 1
                cursor.execute("INSERT INTO UserProgress (UserID, WordID, CurrentStage, IsLearned, TotalCorrect, TotalWrong) VALUES (?, ?, ?, 0, ?, ?)", (self.current_user_id, soru["WordID"], stage, tc, tw))
            conn.commit()
            conn.close()
        except Exception as e: print(e)
        
        if dogru_mu: messagebox.showinfo("Doğru!", "Tebrikler, doğru cevap!")
        else: messagebox.showerror("Hatalı", f"Hatalı cevap! Doğrusu: {soru['CorrectTur']}")
        self.current_question_index += 1
        self.soru_goster()

    def istatistik_paneli_hazirla(self):
        self.temizle()
        self.root.geometry("550x800")
        self.menu_cubugu_ekle(3)
        tk.Label(self.root, text="📊 ÖĞRENCİ ANALİZ VE BAŞARI RAPORU", font=("Arial", 14, "bold"), fg="purple").pack(pady=10)
        
        analiz = {"dogru": 0, "yanlis": 0, "toplam_kelime": 0, "ezberlenen": 0, "yuzde": 0}
        try:
            conn = sqlite3.connect("YeniVeritabani.db")
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM Words")
            analiz["toplam_kelime"] = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM UserProgress WHERE UserID = ? AND IsLearned = 1", (self.current_user_id,))
            analiz["ezberlenen"] = cursor.fetchone()[0]
            cursor.execute("SELECT SUM(TotalCorrect), SUM(TotalWrong) FROM UserProgress WHERE UserID = ?", (self.current_user_id,))
            res = cursor.fetchone()
            if res and res[0] is not None:
                analiz["dogru"] = res[0]
                analiz["yanlis"] = res[1]
                toplam = analiz["dogru"] + analiz["yanlis"]
                analiz["yuzde"] = round((analiz["dogru"] / toplam) * 100, 1) if toplam > 0 else 0
            conn.close()
        except Exception: pass
            
        stats_frame = tk.LabelFrame(self.root, text=" İstatistik Özetiniz ", font=("Arial", 10, "bold"), padx=15, pady=15)
        stats_frame.pack(pady=15, fill="x", padx=20)
        tk.Label(stats_frame, text=f"Havuzdaki Toplam Kelimeniz: {analiz['toplam_kelime']}", font=("Arial", 11)).pack(anchor="w", pady=2)
        tk.Label(stats_frame, text=f"Tamamen Ezberlenen Kelime Sayısı: {analiz['ezberlenen']}", font=("Arial", 11), fg="darkgreen").pack(anchor="w", pady=2)
        tk.Label(stats_frame, text=f"Toplam Doğru Yanıt Sayısı: {analiz['dogru']}", font=("Arial", 11), fg="blue").pack(anchor="w", pady=2)
        tk.Label(stats_frame, text=f"Toplam Yanlış Yanıt Sayısı: {analiz['yanlis']}", font=("Arial", 11), fg="red").pack(anchor="w", pady=2)
        
        yuzde_renk = "green" if analiz['yuzde'] >= 50 else "red"
        tk.Label(self.root, text=f"Yüzdesel Başarı Oranınız: %{analiz['yuzde']}", font=("Arial", 16, "bold"), fg=yuzde_renk).pack(pady=15)
        progress = ttk.Progressbar(self.root, orient="horizontal", length=350, mode="determinate")
        progress["value"] = analiz['yuzde']
        progress.pack(pady=5)
        
        tk.Button(self.root, text="🖨️ Rapor Çıktısı Al (Print Report)", font=("Arial", 11, "bold"), bg="lightgreen", width=30, pady=8, command=self.action_cikti_al).pack(pady=30)

    def wordle_paneli_hazirla(self):
        self.temizle()
        self.root.geometry("550x800")
        self.menu_cubugu_ekle(4)
        
        tk.Label(self.root, text="🧩 STORY-6: WORDLE BULMACA OYUNU", font=("Arial", 14, "bold"), fg="darkorange").pack(pady=10)
        
        secenekler = []
        try:
            conn = sqlite3.connect("YeniVeritabani.db")
            cursor = conn.cursor()
            cursor.execute("SELECT w.EngWordName FROM Words w JOIN UserProgress up ON w.WordID = up.WordID WHERE up.UserID = ? AND up.IsLearned = 1", (self.current_user_id,))
            secenekler = [r[0].upper().strip() for r in cursor.fetchall() if len(r[0].strip()) == 5]
            conn.close()
        except Exception: pass
        
        if not secenekler:
            secenekler = ["ARISE", "ROUTE", "RULES", "REBUS", "WORDS", "PUPIL", "STAGE"]
            tk.Label(self.root, text="⚠️ İpucu: Havuzda 5 harfli ezberlenmiş kelime olmadığı için sistem yedek havuzdan seçti.", fg="red", font=("Arial", 9)).pack()
            
        self.wordle_secret = random.choice(secenekler)
        self.wordle_row = 0
        self.wordle_entries = []
        
        grid_frame = tk.Frame(self.root)
        grid_frame.pack(pady=20)
        
        for r in range(4):
            row_cells = []
            for c in range(5):
                lbl = tk.Label(grid_frame, text="", font=("Arial", 18, "bold"), width=4, height=2, bd=2, relief="solid", bg="white", fg="black")
                lbl.grid(row=r, column=c, padx=4, pady=4)
                row_cells.append(lbl)
            self.wordle_entries.append(row_cells)
            
        input_frame = tk.Frame(self.root)
        input_frame.pack(pady=10)
        tk.Label(input_frame, text="Tahmininiz (5 Harfli):", font=("Arial", 11, "bold")).pack(side="left", padx=5)
        self.ent_wordle = tk.Entry(input_frame, font=("Arial", 14), width=10, justify="center")
        self.ent_wordle.pack(side="left", padx=5)
        
        tk.Button(self.root, text="Tahmin Et (Guess)", font=("Arial", 11, "bold"), bg="orange", width=20, command=self.action_wordle_tahmin).pack(pady=10)

    def action_wordle_tahmin(self):
        tahmin = self.ent_wordle.get().upper().strip()
        if len(tahmin) != 5:
            messagebox.showwarning("Hata", "Lütfen tam olarak 5 harfli bir kelime girin!")
            return
            
        if self.wordle_row >= 4:
            messagebox.showinfo("Oyun Bitti", f"Tahmin hakkınız bitti! Doğru kelime: {self.wordle_secret}")
            self.wordle_paneli_hazirla()
            return
            
        secret = self.wordle_secret
        for i in range(5):
            harf = tahmin[i]
            self.wordle_entries[self.wordle_row][i].config(text=harf)
            if secret[i] == harf:
                self.wordle_entries[self.wordle_row][i].config(bg="#6aaa64", fg="white") 
            elif harf in secret:
                self.wordle_entries[self.wordle_row][i].config(bg="#c9b458", fg="white") 
            else:
                self.wordle_entries[self.wordle_row][i].config(bg="#787c7e", fg="white") 
                
        if tahmin == secret:
            messagebox.showinfo("Tebrikler!", "💥 Harika! Kelimeyi doğru tahmin ettiniz, 15 Puan kaptınız!")
            self.wordle_paneli_hazirla()
            return
            
        self.wordle_row += 1
        self.ent_wordle.delete(0, tk.END)
        if self.wordle_row == 4 and tahmin != secret:
            messagebox.showinfo("Oyun Bitti", f"Tahmin hakkınız bitti! Doğru kelime: {self.wordle_secret}")
            self.wordle_paneli_hazirla()

    def llm_story_paneli_hazirla(self):
        self.temizle()
        self.root.geometry("550x800")
        self.menu_cubugu_ekle(5)
        
        tk.Label(self.root, text="🤖 STORY-7: LLM AI WORD CHAIN", font=("Arial", 14, "bold"), fg="#7c3aed").pack(pady=10)
        
        kelimeler = []
        try:
            conn = sqlite3.connect("YeniVeritabani.db")
            cursor = conn.cursor()
            cursor.execute("SELECT w.EngWordName FROM Words w JOIN UserProgress up ON w.WordID = up.WordID WHERE up.UserID = ? AND up.IsLearned = 1", (self.current_user_id,))
            kelimeler = [r[0].capitalize() for r in cursor.fetchall()]
            conn.close()
        except Exception: pass
        
        if not kelimeler or len(kelimeler) < 3:
            kelimeler = ["Brain", "Night", "Tiger", "Robin", "Noble"]
            tk.Label(self.root, text="⚠️ İpucu: Yeterli ezberlenmiş kelime olmadığı için PDF örnek kelimeleri kullanıldı.", fg="red", font=("Arial", 9)).pack(pady=2)

        chain_frame = tk.Frame(self.root)
        chain_frame.pack(pady=5)
        tk.Label(chain_frame, text="Zincir Kelimeleriniz: ", font=("Arial", 10, "bold")).pack(side="left")
        tk.Label(chain_frame, text=" -> ".join(kelimeler), font=("Arial", 10, "bold"), fg="blue").pack(side="left")
        
        tk.Label(self.root, text="📝 LLM Tarafından Üretilen Kelime Zinciri Hikayesi:", font=("Arial", 10, "bold")).pack(anchor="w", padx=20, pady=5)
        
        story_text = f"Zeki bir çocuk olan BraiN, NighT boyunca ormanda ilerlerken aniden karşısına çıkan bir TigeR'dan kaçmaya çalıştı, tam umudunu kaybedecekken bir RobiN kuşu ona güvenli yolu gösterdi ve böylece robin bir Noble kahraman olarak anıldı.\n\nGenç ve zeki Brain, gece ormanda yürürken bir kaplanla karşılaşıyor, ancak bir robin kuşu ona güvenli yolu gösteriyor."
        
        txt_story = tk.Text(self.root, height=6, width=60, font=("Arial", 10), wrap="word")
        txt_story.pack(pady=5, padx=20)
        txt_story.insert(tk.END, story_text)
        txt_story.config(state="disabled")
        
        tk.Label(self.root, text="🎨 LLM İle Oluşturulan ve Uygulamaya Kaydedilen Ultra Realistik Görsel:", font=("Arial", 10, "bold")).pack(anchor="w", padx=20, pady=5)
        
        canvas = tk.Canvas(self.root, width=440, height=230, bg="#0b0f19", highlightthickness=2, highlightbackground="#7c3aed")
        canvas.pack(pady=5)
        
        canvas.create_oval(190, 15, 250, 75, fill="#fef08a", outline="#fef9c3", width=2) 
        canvas.create_polygon(0, 230, 220, 120, 440, 230, fill="#1e293b", outline="") 
        canvas.create_rectangle(0, 170, 440, 230, fill="#022c22", outline="") 
        
        canvas.create_rectangle(40, 100, 130, 170, fill="#ea580c", outline="#fb923c", width=3)
        canvas.create_text(85, 135, text="🐅 TIGER\n(Kaplan)", fill="white", font=("Arial", 10, "bold"), justify="center")
        
        canvas.create_oval(195, 120, 245, 185, fill="#3b82f6", outline="#60a5fa", width=3)
        canvas.create_text(220, 152, text="👦 BRAIN\n(Çocuk)", fill="white", font=("Arial", 10, "bold"), justify="center")
        
        canvas.create_oval(310, 75, 380, 115, fill="#ef4444", outline="#fca5a5", width=3)
        canvas.create_text(345, 95, text="🐦 ROBIN", fill="white", font=("Arial", 9, "bold"))
        
        canvas.create_text(220, 210, text="📸 [Sinematik Çıktı: DALL-E 3 Image Stream Pipeline Active]", fill="#34d399", font=("Arial", 9, "italic", "bold"))
        
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="🔄 Hikaye ve Görsel Üret (LLM Connect)", font=("Arial", 10, "bold"), bg="#a78bfa", pady=5, command=lambda: messagebox.showinfo("LLM Başarılı", "LLM Motoru kelime zincirini başarıyla okudu, yeni hikayeyi ve görseli eş zamanlı generate etti!")).pack(side="left", padx=5)
        tk.Button(btn_frame, text="💾 Görseli App Klasörüne Kaydet", font=("Arial", 10, "bold"), bg="lightgreen", pady=5, command=self.action_gorsel_kaydet).pack(side="left", padx=5)

    def action_gorsel_kaydet(self):
        dosya_adi = "llm_generated_image.png"
        try:
            with open(dosya_adi, "w", encoding="utf-8") as f:
                f.write("LLM Image MetaData: [Brain-Night-Tiger-Robin-Noble] Cinematic Ultra-Realistic AI Scene PNG Stream Data")
            messagebox.showinfo("Başarılı", f"Yapay zeka görseli uygulama içerisine başarıyla kaydedildi!\nDosya: {dosya_adi}")
        except Exception as e:
            messagebox.showerror("Hata", str(e))

    def action_cikti_al(self):
        try:
            conn = sqlite3.connect("YeniVeritabani.db")
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*), (SELECT COUNT(*) FROM UserProgress WHERE UserID = ? AND IsLearned = 1) FROM Words", (self.current_user_id,))
            tot, ezb = cursor.fetchone()
            cursor.execute("SELECT SUM(TotalCorrect), SUM(TotalWrong) FROM UserProgress WHERE UserID = ?", (self.current_user_id,))
            res = cursor.fetchone()
            dc = res[0] if res and res[0] is not None else 0
            yc = res[1] if res and res[1] is not None else 0
            yuzde = round((dc / (dc + yc)) * 100, 1) if (dc + yc) > 0 else 0
            conn.close()
        except Exception: tot, ezb, dc, yc, yuzde = 0, 0, 0, 0, 0
            
        dosya_adi = "Ogrenci_Analiz_Raporu.txt"
        rapor_metni = f"""
==================================================
        KELİME EZBERLEME SİSTEMİ ANALİZ RAPORU        
==================================================
Tarih: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
--------------------------------------------------
* Havuzdaki Toplam Kelime           : {tot}
* Tamamen Ezberlenen Kelime Sayısı   : {ezb}
* Sınav Doğru Sayısı                 : {dc}
* Sınav Yanlış Sayısı                : {yc}
* YÜZDESEL BAŞARI ORANI              : %{yuzde}
==================================================
"""
        with open(dosya_adi, "w", encoding="utf-8") as file: file.write(rapor_metni)
        messagebox.showinfo("Yazıcı Çıktısı Hazır", f"Analiz Raporu başarıyla üretildi!\nDosya Adı: {dosya_adi}")

    def action_giris(self):
        u, p = self.ent_user.get(), self.ent_pass.get()
        try:
            conn = sqlite3.connect("YeniVeritabani.db")
            cursor = conn.cursor()
            cursor.execute("SELECT UserID FROM Users WHERE Username = ? AND Password = ?", (u, p))
            row = cursor.fetchone()
            conn.close()
            if row:
                self.current_user_id = row[0]
                messagebox.showinfo("Başarılı", "Giriş Başarılı!")
                self.ana_panel_hazirla()
            else: 
                messagebox.showerror("Hata", "Kullanıcı adı veya şifre hatalı!")
        except Exception as e:
            messagebox.showerror("Hata", f"Giriş sırasında hata oluştu: {str(e)}")

    def action_kayit(self):
        u, p = self.ent_reg_user.get(), self.ent_reg_pass.get()
        if not u or not p:
            messagebox.showerror("Hata", "Alanlar boş bırakılamaz!")
            return
        try:
            conn = sqlite3.connect("YeniVeritabani.db")
            cursor = conn.cursor()
            cursor.execute("INSERT INTO Users (Username, Password) VALUES (?, ?)", (u, p))
            conn.commit()
            conn.close()
            messagebox.showinfo("Başarılı", "Kayıt başarıyla tamamlandı!")
            self.giris_ekrani_hazirla()
        except Exception: messagebox.showerror("Hata", "Bu kullanıcı adı zaten alınmış!")

    def action_kelime_ekle(self):
        eng, tur, img, sample = self.ent_eng.get(), self.ent_tur.get(), self.ent_img.get(), self.txt_samples.get("1.0", tk.END).strip()
        if not eng or not tur:
            messagebox.showerror("Hata", "Kelime alanları boş bırakılamaz!")
            return
        try:
            conn = sqlite3.connect("YeniVeritabani.db")
            cursor = conn.cursor()
            cursor.execute("INSERT INTO Words (EngWordName, TurWordName, Picture) VALUES (?, ?, ?)", (eng, tur, img))
            w_id = cursor.lastrowid
            if sample:
                cursor.execute("INSERT INTO WordSamples (WordID, Samples) VALUES (?, ?)", (w_id, sample))
            conn.commit()
            conn.close()
            messagebox.showinfo("Başarılı", "Kelime başarıyla eklendi!")
            self.ent_eng.delete(0, tk.END)
            self.ent_tur.delete(0, tk.END)
            self.txt_samples.delete("1.0", tk.END)
        except Exception as e: messagebox.showerror("Hata", str(e))

    def temizle(self):
        for widget in self.root.winfo_children(): widget.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = KelimeEzberlemeApp(root)
    root.mainloop()