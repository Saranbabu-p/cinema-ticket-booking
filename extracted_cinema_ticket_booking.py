import json 
import os 
import random 
import re 
import tkinter as tk 
from datetime import datetime 
from tkinter import messagebox 
 
DATA = "saran_bookings.json" 
BG, PANEL, CARD, LINE = "#080a14", "#0e1122", "#151a33", "#2a2f4a" 
GOLD, RED, FG, MUTED = "#f0b429", "#e11d2e", "#f5f1e6", "#8c91a8" 
SEAT, BOOKED = "#2b3050", "#5c6074" 
F = "Helvetica" 
TIMES = ["10:00 AM", "01:30 PM", "05:00 PM", "08:30 PM"] 
GENRES = ["All", "Action", "Animation", "Sci-Fi", "Family", "Fantasy"] 
ROWS, COLS, PREMIUM_ROWS = "ABCDEFGHIJ", 14, "EFG" 
POSTERS = "posters"
TICKETS = r"C:\Users\ELCOT\Desktop\MyBookings"
_imgs = {}
 
# title, genres, rating, duration, normal price, premium price, poster colour 
MOVIES = [dict(zip(("title", "genres", "rating", "dur", "normal", "premium", "color"), m)) for m in [ 
    ("Avengers: Doomsday", ["Action", "Sci-Fi"], 8.5, "2h 28m", 200, 250, "#7a1020"), 
    ("Dune: Part Two", ["Sci-Fi", "Adventure"], 8.8, "2h 46m", 200, 250, "#a8501a"), 
    ("Interstellar", ["Sci-Fi", "Drama"], 8.7, "2h 49m", 180, 230, "#1b3a5c"), 
    ("The Batman", ["Action", "Crime"], 7.8, "2h 56m", 200, 250, "#222836"), 
    ("Frozen II", ["Animation", "Family", "Fantasy"], 6.8, "1h 43m", 150, 200, "#2a7fb8"), 
    ("Spider-Man: No Way Home", ["Action", "Sci-Fi"], 8.2, "2h 28m", 180, 230, "#8a1b2e"), 
    ("Guardians of the Galaxy 3", ["Action", "Sci-Fi"], 8.0, "2h 30m", 180, 230, "#5a2a7a"), 
    ("The Super Mario Bros.", ["Animation", "Family"], 7.1, "1h 32m", 150, 200, "#c0392b"), 
    ("Oppenheimer", ["Drama", "Biography"], 8.4, "3h 00m", 200, 250, "#6b3a12"), 
    ("Inside Out 2", ["Animation", "Family", "Fantasy"], 7.9, "1h 40m", 150, 200, "#3b8f8a"), 
]] 
 
def load(): 
    try: 
        with open(DATA, encoding="utf-8") as fh: 
            return json.load(fh) 
    except (OSError, ValueError): 
        return [] 
 
def save(rows): 
    with open(DATA, "w", encoding="utf-8") as fh: 
        json.dump(rows, fh, indent=2, ensure_ascii=False) 
 
def taken(title, time): 
    today = datetime.now().strftime("%d-%m-%Y") 
 
    return {s for b in load() if (b["movie"], b["time"], b["date"]) == (title, time, today) 
            for s in b["seats"]} 
 
def button(parent, text, cmd, bg=GOLD, fg="#111", size=10, **kw): 
    return tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg, font=(F, size, "bold"), bd=0, 
                     activebackground=RED, activeforeground="white", cursor="hand2", **kw) 
 
def label(parent, text="", size=10, bold=False, fg=FG, bg=None, **kw): 
    return tk.Label(parent, text=text, font=(F, size, "bold" if bold else "normal"), fg=fg, 
                    bg=bg or parent["bg"], **kw) 
 
def load_img(title, w, h): 
    slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_") 
    if (slug, w, h) not in _imgs: 
        img = None 
        for ext in (".png", ".gif"): 
            try: 
                img = tk.PhotoImage(file=os.path.join(POSTERS, slug + ext)) 
                img = img.subsample(max(1, int(min(img.width() / w, img.height() / h)))) 
                break 
            except tk.TclError: 
                img = None 
        _imgs[(slug, w, h)] = img 
    return _imgs[(slug, w, h)] 
 
def poster(parent, m, w, h, size=11, name=True): 
    c = tk.Canvas(parent, width=w, height=h, bg=m["color"], highlightthickness=0) 
    img = load_img(m["title"], w, h) 
    if img:  # real poster found: show it (canvas clips the overflow) 
        c.create_image(w // 2, h // 2, image=img) 
        return c 
    c.create_rectangle(0, h * 0.55, w, h, fill="#000000", stipple="gray50", width=0) 
    c.create_oval(w * 0.55, -h * 0.2, w * 1.3, h * 0.5, fill="#ffffff", stipple="gray12", width=0) 
    if name: 
        c.create_text(w / 2, h * 0.72, text=m["title"].upper(), fill="white", width=w - 16, 
                      font=(F, size, "bold"), justify="center") 
    return c 
 
def save_ticket(b): 
    os.makedirs(TICKETS, exist_ok=True) 
    path = os.path.join(TICKETS, b["id"] + ".txt") 
    fields = [("Booking ID", b["id"]), ("Movie", b["movie"]), ("Show Time", f"{b['time']} ({b['date']})"),
              ("Seats", ", ".join(b["seats"])), ("Amount", f"Rs. {b['total']}"), ("Email", b["email"]), 
              ("Booked On", b["booked_on"])] 
    lines = ["=" * 44, "        NOVA CINEMA - MOVIE TICKET", "=" * 44] 
    lines += [f"{k:<11}: {v}" for k, v in fields] + ["=" * 44, "Thank you for choosing Nova Cinema!"] 
    with open(path, "w", encoding="utf-8") as fh: 
        fh.write("\n".join(lines) + "\n") 
    return path 
 
 
def seat_label(seats): 
    return ", ".join(sorted(seats, key=lambda s: (s[0], int(s[1:])))) or "None" 
 
class NovaCinema(tk.Tk): 
    def __init__(self): 
        super().__init__() 
        self.title("Nova Cinema") 
        self.geometry("1120x730") 
        self.minsize(1000, 700) 
        self.configure(bg=BG) 
        self.email = "" 
        self.genre = "All" 
        self.search = tk.StringVar() 
        self.search.trace_add("write", lambda *_: self.render_cards()) 
        self.login_screen() 
 
    def wipe(self, widget): 
        for w in widget.winfo_children(): 
            w.destroy() 
 
    def login_screen(self): 
        self.wipe(self) 
        c = tk.Canvas(self, bg=BG, highlightthickness=0) 
        c.pack(fill="both", expand=True) 
        for i in range(0, 1200, 120):  # cinema-style spotlight beams 
            c.create_polygon(560, 0, i, 730, i + 60, 730, fill="#1a1530", outline="") 
        label(c, "NOVA", 54, True, GOLD).place(relx=.5, rely=.13, anchor="center") 
        label(c, "C I N E M A", 20, True, FG).place(relx=.5, rely=.24, anchor="center") 
        label(c, "MORE MOVIES  +  MORE EMOTIONS", 10, False, MUTED).place(relx=.5, 
rely=.30, anchor="center") 
        box = tk.Frame(c, bg=PANEL, padx=34, pady=26, highlightbackground=LINE, 
highlightthickness=1) 
        box.place(relx=.5, rely=.62, anchor="center") 
        label(box, "Welcome Back!", 20, True).pack(anchor="w") 
        label(box, "Log in to book your favourite movies", 10, fg=MUTED).pack(anchor="w", pady=(2, 
16)) 
        var = tk.StringVar() 
        entry = tk.Entry(box, textvariable=var, font=(F, 12), width=32, bg=CARD, fg=FG, 
                         insertbackground=FG, relief="flat") 
        entry.pack(ipady=9) 
        entry.focus() 
        err = label(box, "", 9, fg=RED) 
        err.pack(anchor="w", pady=4) 
 
        def go(_e=None): 
            if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", var.get().strip()): 
                err.config(text="Please enter a valid email address.") 
                return 
            self.email = var.get().strip() 
 
            self.main_shell() 
        button(box, "Explore Movies  →", go, size=12).pack(fill="x", ipady=8, pady=(6, 10)) 
        label(box, "Good movies. Great memories.", 9, fg=MUTED).pack() 
        entry.bind("<Return>", go) 
 
    def main_shell(self): 
        self.wipe(self) 
        side = tk.Frame(self, bg=PANEL, width=170) 
        side.pack(side="left", fill="y") 
        side.pack_propagate(False) 
        label(side, "▣ NOVA", 15, True, GOLD).pack(pady=(18, 24)) 
        self.nav = {} 
        for name, cmd in (("Movies", self.movies_page), ("My Bookings", self.bookings_page), 
                          ("Profile", self.profile_page)): 
            b = tk.Button(side, text="   " + name, anchor="w", font=(F, 11), bg=PANEL, fg=FG, bd=0, 
                          activebackground=GOLD, cursor="hand2", command=cmd) 
            b.pack(fill="x", ipady=10, padx=8, pady=2) 
            self.nav[name] = b 
        button(side, "⏻  Exit", self.destroy, bg=PANEL, fg=FG, size=11).pack(side="bottom", fill="x", 
pady=14) 
        self.content = tk.Frame(self, bg=BG) 
        self.content.pack(side="left", fill="both", expand=True) 
        self.movies_page() 
 
    def page(self, active=None): 
        self.wipe(self.content) 
        for name, b in self.nav.items(): 
            b.config(bg=GOLD if name == active else PANEL, fg="#111" if name == active else FG) 
 
    def movies_page(self): 
        self.page("Movies") 
        top = tk.Frame(self.content, bg=BG) 
        top.pack(fill="x", padx=22, pady=(18, 6)) 
        tk.Entry(top, textvariable=self.search, font=(F, 11), width=30, bg=CARD, fg=FG, 
                 insertbackground=FG, relief="flat").pack(side="left", ipady=7) 
        self.chips = {} 
        for g in reversed(GENRES): 
            b = button(top, g, lambda g=g: self.set_genre(g), bg=CARD, fg=FG, padx=12, pady=4) 
            b.pack(side="right", padx=3) 
            self.chips[g] = b 
        label(self.content, "▣  Now Showing", 15, True, GOLD).pack(anchor="w", padx=22, pady=(8, 
4)) 
        self.grid_area = tk.Frame(self.content, bg=BG) 
        self.grid_area.pack(fill="both", expand=True, padx=16) 
        self.set_genre(self.genre) 
 
    def set_genre(self, g): 
        self.genre = g 
        for name, b in self.chips.items(): 
            b.config(bg=GOLD if name == g else CARD, fg="#111" if name == g else FG) 
 
        self.render_cards() 
 
    def render_cards(self): 
        if not getattr(self, "grid_area", None) or not self.grid_area.winfo_exists(): 
            return 
        self.wipe(self.grid_area) 
        q = self.search.get().lower().strip() 
        shown = [m for m in MOVIES if (self.genre == "All" or self.genre in m["genres"]) 
                 and q in m["title"].lower()] 
        if not shown: 
            label(self.grid_area, "No movies found.", 13, fg=MUTED).pack(pady=40) 
        for i, m in enumerate(shown): 
            card = tk.Frame(self.grid_area, bg=CARD, padx=6, pady=6) 
            card.grid(row=i // 5, column=i % 5, padx=7, pady=7, sticky="n") 
            poster(card, m, 150, 175, 10).pack() 
            label(card, m["title"], 9, True, wraplength=145, height=2).pack(anchor="w", pady=(6, 0)) 
            label(card, " | ".join(m["genres"][:2]), 8, fg=MUTED).pack(anchor="w") 
            label(card, f"★ {m['rating']}   {m['dur']}", 8, fg=GOLD).pack(anchor="w") 
            label(card, f"Normal ₹{m['normal']}   Premium ₹{m['premium']}", 8, 
fg=MUTED).pack(anchor="w", pady=2) 
            button(card, "Book Now", lambda m=m: self.seats_page(m), bg=CARD, fg=GOLD, 
size=9).pack(fill="x", ipady=3) 
 
    def seats_page(self, m): 
        self.page("Movies") 
        self.m, self.picked = m, set() 
        self.time = tk.StringVar(value=TIMES[1]) 
        label(self.content, "Select Your Seats", 18, True).pack(anchor="w", padx=22, pady=(14, 8)) 
        body = tk.Frame(self.content, bg=BG) 
        body.pack(fill="both", expand=True, padx=22) 
        left = tk.Frame(body, bg=PANEL, padx=14, pady=12, width=250) 
        left.pack(side="left", fill="y") 
        left.pack_propagate(False) 
        poster(left, m, 90, 120, 7).pack(anchor="w") 
        label(left, m["title"], 12, True, wraplength=220).pack(anchor="w", pady=(6, 0)) 
        label(left, f"★ {m['rating']}   {' | '.join(m['genres'])}", 8, fg=GOLD, 
wraplength=220).pack(anchor="w") 
        label(left, "Show Time", 10, True).pack(anchor="w", pady=(12, 4)) 
        times = tk.Frame(left, bg=PANEL) 
        times.pack(anchor="w") 
        self.time_btns = {} 
        for i, t in enumerate(TIMES): 
            b = button(times, t, lambda t=t: self.set_time(t), bg=CARD, fg=FG, size=8, width=9) 
            b.grid(row=i // 2, column=i % 2, padx=2, pady=2, ipady=3) 
            self.time_btns[t] = b 
        label(left, "Ticket Price", 10, True).pack(anchor="w", pady=(12, 4)) 
        for name, price, col in (("Normal", m["normal"], SEAT), ("Premium", m["premium"], GOLD)): 
            row = tk.Frame(left, bg=CARD, padx=8, pady=5) 
            row.pack(fill="x", pady=2) 
            tk.Label(row, bg=col, width=2).pack(side="left") 
 
            label(row, f"  {name}", 10, bg=CARD).pack(side="left") 
            label(row, f"₹{price}", 10, True, GOLD, bg=CARD).pack(side="right") 
        self.sum_seats, self.sum_total = tk.StringVar(), tk.StringVar() 
        box = tk.Frame(left, bg=CARD, padx=8, pady=8) 
        box.pack(fill="x", pady=(12, 0)) 
        label(box, "Booking Summary", 10, True, bg=CARD).pack(anchor="w") 
        tk.Label(box, textvariable=self.sum_seats, bg=CARD, fg=MUTED, font=(F, 9), 
wraplength=210).pack(anchor="w") 
        tk.Label(box, textvariable=self.sum_total, bg=CARD, fg=GOLD, font=(F, 13, 
"bold")).pack(anchor="w") 
        right = tk.Frame(body, bg=BG) 
        right.pack(side="left", fill="both", expand=True, padx=(18, 0)) 
        label(right, "S C R E E N", 11, True, fg=BG, bg=GOLD).pack(fill="x", padx=60, pady=(0, 16)) 
        self.seat_area = tk.Frame(right, bg=BG) 
        self.seat_area.pack() 
        legend = tk.Frame(right, bg=BG) 
        legend.pack(pady=12) 
        for text, col in (("Available", SEAT), ("Selected", RED), ("Premium", "#a47c12"), ("Booked", 
BOOKED)): 
            tk.Label(legend, bg=col, width=2).pack(side="left", padx=(12, 3)) 
            label(legend, text, 9, fg=MUTED).pack(side="left") 
        nav = tk.Frame(right, bg=BG) 
        nav.pack(fill="x", pady=8) 
        for text, cmd, bg, fg in (("←  Back", self.movies_page, CARD, FG), 
                                  ("Confirm Booking  →", self.confirm, RED, "white")): 
            button(nav, text, cmd, bg=bg, fg=fg, size=11).pack(side="left", expand=True, fill="x", 
padx=6, ipady=8) 
        self.set_time(TIMES[1]) 
 
    def price(self, seat): 
        return self.m["premium"] if seat[0] in PREMIUM_ROWS else self.m["normal"] 
 
    def set_time(self, t): 
        self.time.set(t) 
        for name, b in self.time_btns.items(): 
            b.config(bg=GOLD if name == t else CARD, fg="#111" if name == t else FG) 
        self.draw_seats() 
 
    def draw_seats(self): 
        self.wipe(self.seat_area) 
        self.picked.clear() 
        self.btns = {} 
        booked = taken(self.m["title"], self.time.get()) 
        for r, row in enumerate(ROWS): 
            label(self.seat_area, row, 9, fg=MUTED).grid(row=r, column=0, padx=6) 
            for n in range(1, COLS + 1): 
                s = f"{row}{n}" 
                base = BOOKED if s in booked else ("#a47c12" if row in PREMIUM_ROWS else SEAT) 
                b = tk.Button(self.seat_area, bg=base, width=2, height=1, bd=0, cursor="hand2", 
                              activebackground=RED, state="disabled" if s in booked else "normal", 
 
                              command=lambda s=s: self.toggle(s)) 
                b.grid(row=r, column=n + (n > COLS // 2), padx=2, pady=3) 
                self.btns[s] = (b, base) 
        self.summary() 
 
    def toggle(self, s): 
        b, base = self.btns[s] 
        if s in self.picked: 
            self.picked.discard(s) 
            b.config(bg=base) 
        else: 
            self.picked.add(s) 
            b.config(bg=RED) 
        self.summary() 
 
    def summary(self): 
        self.sum_seats.set("Selected Seats : " + seat_label(self.picked)) 
        self.sum_total.set(f"Total : ₹{sum(self.price(s) for s in self.picked)}") 
 
    def confirm(self): 
        if not self.picked: 
            return messagebox.showwarning("No seats", "Please select at least one seat.") 
        t = self.time.get() 
        if self.picked & taken(self.m["title"], t): 
            messagebox.showerror("Sorry", "Some seats were just booked. Please choose again.") 
            return self.draw_seats() 
        now = datetime.now() 
        seats = sorted(self.picked, key=lambda s: (s[0], int(s[1:]))) 
        b = {"id": "NC" + now.strftime("%y%m%d%H%M%S"), "movie": self.m["title"], "time": t, 
             "date": now.strftime("%d-%m-%Y"), "seats": seats, "email": self.email, 
             "total": sum(self.price(s) for s in seats), "booked_on": now.strftime("%d-%m-%Y %I:%M %p"),
             "color": self.m["color"]} 
        save(load() + [b]) 
        self.ticket_page(b, save_ticket(b)) 
 
    def qr(self, parent, seed, cell=6, n=21): 
        rnd = random.Random(seed) 
        c = tk.Canvas(parent, width=n * cell, height=n * cell, bg="white", highlightthickness=0) 
        finder = lambda x, y: (x < 7 and y < 7) or (x > n - 8 and y < 7) or (x < 7 and y > n - 8) 
        for x in range(n): 
            for y in range(n): 
                ex, ey = x % (n - 7), y % (n - 7) 
                on = max(abs(ex % 7 - 3), abs(ey % 7 - 3)) != 2 if finder(x, y) else rnd.random() > .5 
                if on: 
                    c.create_rectangle(x * cell, y * cell, (x + 1) * cell, (y + 1) * cell, fill="black", width=0) 
        return c 
 
    def ticket_page(self, b, path): 
        self.page("Movies") 
 
        label(self.content, "✔", 44, True, GOLD).pack(pady=(40, 0)) 
        label(self.content, "Booking Confirmed!", 22, True).pack() 
        label(self.content, "Your movie ticket has been booked successfully.", 10, 
fg=MUTED).pack(pady=(0, 18)) 
        edge = tk.Frame(self.content, bg=GOLD, padx=2, pady=2) 
        edge.pack() 
        t = tk.Frame(edge, bg=PANEL, padx=24, pady=20) 
        t.pack() 
        label(t, "NOVA CINEMA", 16, True, GOLD).grid(row=0, column=0, columnspan=3, pady=(0, 
12)) 
        poster(t, {"title": b["movie"], "color": b["color"]}, 110, 150, 8).grid(row=1, column=0, padx=(0, 
20)) 
        info = tk.Frame(t, bg=PANEL) 
        info.grid(row=1, column=1, sticky="n") 
        rows = [("Movie", b["movie"]), ("Show Time", f"{b['time']} ({b['date']})"), 
                ("Seats", ", ".join(b["seats"])), ("Amount", f"₹{b['total']}"), 
                ("Booking ID", b["id"]), ("Email", b["email"]), ("Date", b["booked_on"])] 
        for i, (k, v) in enumerate(rows): 
            label(info, k, 10, True, MUTED, anchor="w", width=11).grid(row=i, column=0, sticky="w", 
pady=2) 
            label(info, v, 10, True, FG, wraplength=260, justify="left").grid(row=i, column=1, 
sticky="w") 
        qr = tk.Frame(t, bg=PANEL) 
        qr.grid(row=1, column=2, padx=(24, 0)) 
        self.qr(qr, b["id"]).pack() 
        label(qr, "Scan for details", 8, fg=MUTED).pack(pady=4) 
        button(self.content, "⌂   OK", self.movies_page, bg=CARD, fg=GOLD, size=12, 
width=14).pack(pady=22, ipady=6) 
        label(self.content, f"Ticket saved to {path}", 9, fg=MUTED).pack() 
        label(self.content, "Thank you for choosing Nova Cinema!", 10, fg=MUTED).pack() 
 
    def bookings_page(self): 
        self.page("My Bookings") 
        label(self.content, "My Bookings", 18, True).pack(anchor="w", padx=22, pady=(16, 8)) 
        rows = [b for b in load() if b["email"] == self.email][::-1] 
        if not rows: 
            return label(self.content, "You have no bookings yet.", 12, fg=MUTED).pack(pady=40) 
        for b in rows[:6]: 
            card = tk.Frame(self.content, bg=CARD, padx=14, pady=10) 
            card.pack(fill="x", padx=22, pady=5) 
            poster(card, {"title": b["movie"], "color": b["color"]}, 46, 60, 6, False).pack(side="left", 
padx=(0, 14)) 
            info = tk.Frame(card, bg=CARD) 
            info.pack(side="left") 
            label(info, f"{b['movie']}   ·   {b['id']}", 12, True, GOLD).pack(anchor="w") 
            label(info, f"{b['date']}  {b['time']}   |   Seats: {', '.join(b['seats'])}   |   ₹{b['total']}", 
                  10, fg=FG).pack(anchor="w") 
            button(card, "Cancel", lambda b=b: self.cancel(b), bg=RED, fg="white", 
padx=12).pack(side="right") 
 
 
    def cancel(self, b): 
        if messagebox.askyesno("Cancel booking", f"Cancel booking {b['id']}?"): 
            save([x for x in load() if x["id"] != b["id"]]) 
            self.bookings_page() 
 
    def profile_page(self): 
        self.page("Profile") 
        mine = [b for b in load() if b["email"] == self.email] 
        label(self.content, "Profile", 18, True).pack(anchor="w", padx=22, pady=(16, 12)) 
        card = tk.Frame(self.content, bg=CARD, padx=30, pady=24) 
        card.pack(padx=22, anchor="w") 
        label(card, " ", 40, bg=CARD).pack(anchor="w") 
        label(card, self.email, 14, True, GOLD, bg=CARD).pack(anchor="w", pady=(4, 12)) 
        for t in (f"Total bookings : {len(mine)}", f"Total spent : ₹{sum(b['total'] for b in mine)}"): 
            label(card, t, 11, bg=CARD).pack(anchor="w", pady=2) 
        button(card, "Log out", self.login_screen, bg=RED, fg="white", size=11, width=14).pack( 
            anchor="w", pady=(18, 0), ipady=4) 
 
if __name__ == "__main__": 
    NovaCinema().mainloop()
