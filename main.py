import hashlib
import sqlite3
import customtkinter as ctk

# إعدادات المظهر العام للمكتبة
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

# --- 1. إنشاء قاعدة البيانات والجدول ---
conn = sqlite3.connect("users.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        Username TEXT UNIQUE,
        Password TEXT
    )
""")
conn.commit()


# --- دالة تشفير كلمة المرور ---
def hash_password(password):
  return hashlib.sha256(password.encode("utf-8")).hexdigest()


# --- 2. نافذة لوحة التحكم (Dashboard) المتكاملة ---
def open_dashboard(username):
  dashboard = ctk.CTkToplevel(app)
  dashboard.title("لوحة التحكم الرئيسية")
  dashboard.geometry("700x500")
  dashboard.resizable(False, False)
  dashboard.grab_set()

  # 1. القائمة الجانبية (Sidebar)
  sidebar_frame = ctk.CTkFrame(dashboard, width=200, corner_radius=0)
  sidebar_frame.pack(side="left", fill="y")

  logo_label = ctk.CTkLabel(
      sidebar_frame, text="لوحة التحكم", font=("Arial", 20, "bold")
  )
  logo_label.pack(pady=30)

  # 2. منطقة المحتوى الديناميكي
  content_frame = ctk.CTkFrame(dashboard, fg_color="transparent")
  content_frame.pack(side="right", expand=True, fill="both", padx=20, pady=20)

  # دالة تفريغ المحتوى
  def clear_content():
    for widget in content_frame.winfo_children():
      widget.destroy()

  # دالة عرض الصفحة الرئيسية
  def show_home():
    clear_content()

    home_title = ctk.CTkLabel(
        content_frame,
        text=f"مرحباً بك مجدداً، {username}! 🚀",
        font=("Arial", 20, "bold"),
    )
    home_title.pack(anchor="e", pady=(0, 20))

    cards_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
    cards_frame.pack(fill="x", pady=10)

    try:
      cursor.execute("SELECT COUNT(*) FROM users")
      total_users = cursor.fetchone()[0]
    except:
      total_users = 1

    card1 = ctk.CTkFrame(cards_frame, width=210, height=100, corner_radius=10)
    card1.pack(side="left", padx=5)
    card1.pack_propagate(False)

    ctk.CTkLabel(
        card1, text="إجمالي المستخدمين", font=("Arial", 14), text_color="gray"
    ).pack(pady=(15, 5))
    ctk.CTkLabel(
        card1, text=str(total_users), font=("Arial", 22, "bold")
    ).pack()

    card2 = ctk.CTkFrame(cards_frame, width=210, height=100, corner_radius=10)
    card2.pack(side="left", padx=5)
    card2.pack_propagate(False)

    ctk.CTkLabel(
        card2, text="حالة النظام", font=("Arial", 14), text_color="gray"
    ).pack(pady=(15, 5))
    ctk.CTkLabel(
        card2, text="متصل وآمن ✅", font=("Arial", 16, "bold"), text_color="#33FF33"
    ).pack(pady=5)

    info_box = ctk.CTkFrame(content_frame, fg_color=("#EBEBEB", "#2B2B2B"))
    info_box.pack(fill="x", pady=30, ipady=15)

    ctk.CTkLabel(
        info_box,
        text="💡 نصيحة النظام: يمكنك التنقل بين الأقسام عبر القائمة الجانبية.",
        font=("Arial", 13),
    ).pack(pady=5)

  # دالة عرض صفحة الإعدادات
  def show_settings():
    clear_content()

    settings_title = ctk.CTkLabel(
        content_frame, text="إعدادات الحساب ⚙️", font=("Arial", 20, "bold")
    )
    settings_title.pack(anchor="e", pady=(0, 20))

    pass_frame = ctk.CTkFrame(content_frame, fg_color=("#F0F0F0", "#2B2B2B"))
    pass_frame.pack(fill="x", pady=10, padx=5, ipady=10)

    ctk.CTkLabel(
        pass_frame, text="تغيير كلمة المرور", font=("Arial", 16, "bold")
    ).pack(anchor="e", padx=20, pady=10)

    old_pass_entry = ctk.CTkEntry(
        pass_frame,
        placeholder_text="كلمة المرور الحالية",
        show="●",
        width=250,
        justify="right",
    )
    old_pass_entry.pack(pady=5)

    new_pass_entry = ctk.CTkEntry(
        pass_frame,
        placeholder_text="كلمة المرور الجديدة",
        show="●",
        width=250,
        justify="right",
    )
    new_pass_entry.pack(pady=5)

    settings_msg = ctk.CTkLabel(pass_frame, text="", font=("Arial", 12))
    settings_msg.pack(pady=5)

    def update_password():
      old_p = old_pass_entry.get().strip()
      new_p = new_pass_entry.get().strip()

      if not old_p or not new_p:
        settings_msg.configure(
            text="الرجاء ملء جميع الحقول!", text_color="#FF3333"
        )
        return

      hashed_old = hash_password(old_p)

      cursor.execute(
          "SELECT * FROM users WHERE Username = ? AND Password = ?",
          (username, hashed_old),
      )
      user_check = cursor.fetchone()

      if user_check:
        hashed_new = hash_password(new_p)
        cursor.execute(
            "UPDATE users SET Password = ? WHERE Username = ?",
            (hashed_new, username),
        )
        conn.commit()
        settings_msg.configure(
            text="تم تغيير كلمة المرور بنجاح! ✅", text_color="#33FF33"
        )
        old_pass_entry.delete(0, "end")
        new_pass_entry.delete(0, "end")
      else:
        settings_msg.configure(
            text="كلمة المرور الحالية غير صحيحة!", text_color="#FF3333"
        )

    save_btn = ctk.CTkButton(
        pass_frame,
        text="حفظ التغييرات",
        command=update_password,
        fg_color="#28a745",
        hover_color="#218838",
    )
    save_btn.pack(pady=10)

  def logout():
    dashboard.destroy()
    app.deiconify()

  # أزرار الـ Sidebar
  home_btn = ctk.CTkButton(
      sidebar_frame, text="الرئيسية", command=show_home, width=160
  )
  home_btn.pack(pady=10)

  settings_btn = ctk.CTkButton(
      sidebar_frame, text="الإعدادات", command=show_settings, width=160
  )
  settings_btn.pack(pady=10)

  logout_btn = ctk.CTkButton(
      sidebar_frame,
      text="تسجيل الخروج",
      fg_color="#FF3333",
      hover_color="#CC0000",
      command=logout,
      width=160,
  )
  logout_btn.pack(side="bottom", pady=30)

  # تشغيل الصفحة الرئيسية افتراضياً عند فتح اللوحة
  show_home()


# --- 3. نافذة تسجيل الدخول الرئيسية ---
app = ctk.CTk()
app.title("نظام تسجيل الدخول")
app.geometry("400x480")
app.resizable(False, False)


def register_user():
  username = username_entry.get().strip()
  password = password_entry.get().strip()

  if not username or not password:
    message_label.configure(
        text="الرجاء ملء جميع الحقول!", text_color="#FF3333"
    )
    return

  hashed_pass = hash_password(password)

  try:
    cursor.execute(
        "INSERT INTO users (Username, Password) VALUES (?, ?)",
        (username, hashed_pass),
    )
    conn.commit()
    message_label.configure(
        text="تم إنشاء الحساب بنجاح! يمكنك الدخول الآن.", text_color="#33FF33"
    )
    username_entry.delete(0, "end")
    password_entry.delete(0, "end")
  except sqlite3.IntegrityError:
    message_label.configure(
        text="اسم المستخدم مسجل مسبقاً!", text_color="#FF3333"
    )


def login_user():
  username = username_entry.get().strip()
  password = password_entry.get().strip()

  if not username or not password:
    message_label.configure(
        text="الرجاء ملء جميع الحقول!", text_color="#FF3333"
    )
    return

  hashed_pass = hash_password(password)

  cursor.execute(
      "SELECT * FROM users WHERE Username = ? AND Password = ?",
      (username, hashed_pass),
  )
  user = cursor.fetchone()

  if user:
    message_label.configure(text="تم تسجيل الدخول بنجاح!", text_color="#33FF33")
    username_entry.delete(0, "end")
    password_entry.delete(0, "end")
    app.withdraw()
    open_dashboard(username)
  else:
    message_label.configure(
        text="اسم المستخدم أو كلمة المرور غير صحيحة!", text_color="#FF3333"
    )


def toggle_password():
  if password_entry.cget("show") == "●":
    password_entry.configure(show="")
    show_pass_btn.configure(text="🔒")
  else:
    password_entry.configure(show="●")
    show_pass_btn.configure(text="👁")


# --- واجهة المستخدم لتسجيل الدخول ---
title_label = ctk.CTkLabel(
    app, text="نظام تسجيل الدخول", font=("Arial", 22, "bold")
)
title_label.pack(pady=20)

username_entry = ctk.CTkEntry(
    app, placeholder_text="اسم المستخدم", width=250, justify="right"
)
username_entry.pack(pady=10)

password_frame = ctk.CTkFrame(master=app, fg_color="transparent")
password_frame.pack(pady=10)

password_entry = ctk.CTkEntry(
    master=password_frame,
    placeholder_text="كلمة المرور",
    show="●",
    width=210,
    justify="right",
)
password_entry.pack(side="left", padx=(0, 5))

show_pass_btn = ctk.CTkButton(
    master=password_frame, text="👁", width=35, command=toggle_password
)
show_pass_btn.pack(side="left")

login_btn = ctk.CTkButton(master=app, text="تسجيل الدخول", command=login_user)
login_btn.pack(pady=15)

register_btn = ctk.CTkButton(
    master=app, text="إنشاء حساب جديد", command=register_user
)
register_btn.pack(pady=5)

message_label = ctk.CTkLabel(master=app, text="", font=("Arial", 12))
message_label.pack(pady=15)


def on_closing():
  conn.close()
  app.destroy()


app.protocol("WM_DELETE_WINDOW", on_closing)

app.mainloop()