import tkinter as tk
from tkinter import messagebox, filedialog
import time, requests, fitz
from translate import Translator
from googletrans import Translator
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

class App:
    def __init__(self, master):
        self.master = master
        self.master.title("PDFTranslator")
        self.master.geometry("500x500")

        self.fichier="" 
        self.langue_code = ""

        self.menu = tk.Menu(self.master)
        self.master.config(menu=self.menu)

        self.menu_info = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="Informations", menu=self.menu_info)
        self.menu_info.add_command(label="Informations", command=self.afficher_info)

        self.menu_quitter = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="Quitter", menu=self.menu_quitter)
        self.menu_quitter.add_command(label="Quitter", command=self.master.quit)

        texte="""
        BIENVENU !
    Veuillez cliquer le bouton ci-dessous 
    pour choisir un fichier pdf à traduire

    """
        self.label_bienvenue = tk.Label(self.master, text=texte, fg="blue", font=("Helvetica", 10))
        self.label_bienvenue.pack(pady=10)

        self.rapport = tk.Label(self.master, text="", fg="yellow", font=("Helvetica", 10))
        self.rapport.pack(pady=10)

        self.bouton_ouvrir = tk.Button(self.master, text="Choisir", bg="blue", command=self.ouvrir_fichier)
        self.bouton_ouvrir.pack(pady=20)

    def ouvrir_fichier(self):
        if not self.fichier:
            self.fichier = filedialog.askopenfilename()
            if self.fichier and self.fichier.endswith(".pdf"):
                self.label_bienvenue.config(text=f"fichier choisi :\n{self.fichier}")
                self.rapport.config(text="")
                self.bouton_ouvrir.config(text="Traduire", bg="green")
            else:
                self.rapport.config(text="Erreur : le fichier n'est pas pdf\nChoisissez un autre fichier", fg="red")
                self.fichier=""
        else:
            self.langue_ask()

    def langue_ask(self):
        self.fenetre = tk.Toplevel(self.master)
        self.fenetre.title("Sélection Du Language")
        label = tk.Label(self.fenetre, text="Saisissez une langue de traduction :")
        label.pack(pady=20)
        self.champs = tk.Entry(self.fenetre)
        self.champs.pack(pady=20)
        self.bouton = tk.Button(self.fenetre, text="Next", bg="blue", command=self.recup)
        self.bouton.pack(pady=10)
    
    def recup(self):
        a = self.champs.get()
        self.fenetre.destroy()
        self.langue_code = self.lang_code(a)
        if not self.langue_code:
            self.rapport.config(text="Erreur : Langue not supported !", fg="red")
            self.fichier=""
            self.langue_code=""
            self.bouton_ouvrir.config(text="Choisir", bg="blue")
            self.label_bienvenue.config(text="")
            self.fenetre.destroy()
            return ""
        self.main()

    def afficher_info(self):
        texte="""
      Merci d'avoir choisis notre application !
Cette application est conçue pour traduire des fichiers 
PDF.
Vous Sélectionnez un fichier PDF et l'appli se charge 
de le traduire.

          Developpeur : BABA TOP
          Contact     : diakhou666@gmail.com
          Adresse     : SENEGAL

    """
        messagebox.showinfo("Informations", texte)

    def check_internet(self):
        try:
            response = requests.get("https://www.google.com", timeout=5)
            return response.status_code == 200
        except requests.ConnectionError:
            return False
        except requests.Timeout:
            return False

    def lang_code(self, langue):
        try:
            lang_dict = {
                "francais": "fr",
                "anglais": "en",
                "arabe": "ar"
            }
            return lang_dict.get(langue.lower(), "")
        except :
            return ""

    def save(self, pages_info, name):
        with open(f"file_{name}.txt", "w", encoding="utf-8") as f:
            for page in pages_info:
                for info in page:
                    if "text" in info and info["text"]:
                        f.write(f"{info['text']}\n\n")

    def extraire_texte_mise_en_page(self, pdf_file):
        pages_info = []
        with fitz.open(pdf_file) as pdf:
            for page in pdf:
                page_data = []
                full_text = ""
                for block in page.get_text("dict")["blocks"]:
                    if block["type"] == 0:
                        for line in block["lines"]:
                            for span in line["spans"]:
                                texte_original = span["text"]
                                bbox = span["bbox"]  # Récupérer la bbox du span
                                font = span["font"]  # Récupérer la police
                                size = span["size"]  # Récupérer la taille
                                page_data.append({
                                    "text": texte_original,
                                    "font": font,
                                    "size": size,
                                    "bbox": bbox,
                                })
                pages_info.append(page_data)
        return pages_info

    def traduire_texte(self, texte, langue_dest='fr'):
        try:
            translator = Translator(to_lang=langue_dest)
            translation = translator.translate(texte)
            return translation
        except Exception as e:
            if "MYMEMORY WARNING" in str(e):
                return ""

    def traduire_texte_google(self, texte, langue_dest='fr'):
        try:
            translator = Translator()
            translation = translator.translate(texte, dest=langue_dest)
            if translation.text:
                return translation.text
            else:
                return traduire_texte_other(texte, langue_src='en', langue_dest=langue_dest)
        except Exception as e:
            return ""

    def creer_pdf(self, pages_info, nom_fichier):
        c = canvas.Canvas(nom_fichier, pagesize=letter)
        width, height = letter
        total_elements = sum(len(page) for page in pages_info)
        count = 0
        margin = 35
        for page_data in pages_info:
            for info in page_data:
                count += 1
                self.rapport.config(text=f"Ajout d'élément au PDF : {count}/{total_elements}", fg="blue")
                self.master.update()
                if "text" in info and info["text"] is not None:
                    font = info.get("font", "Helvetica")
                    size = info.get("size", 10) 
                    try:
                        c.setFont(font, size)  # Définir la police et la taille
                    except Exception as e:
                        c.setFont("Helvetica", size)  # Valeur par défaut en cas d'erreur
                    if len(info["bbox"]) >= 4:
                        x, y = info["bbox"][0] + margin, height - info["bbox"][1]
                        c.drawString(x, y, info["text"])
                    else:
                        self.rapport.config(text="Aucune bbox valide pour le texte :", fg="red")
            c.showPage()
        c.save()
        self.rapport.config(text="PDF créé avec succès !", fg="green")

    def main(self):
        network = self.check_internet()
        if not network :
            self.rapport.config(text="Erreur : No internet connexion !", fg="red")
            return ""
        else:
            self.bouton_ouvrir.pack_forget()
            self.rapport.config(text="Extraction du texte en cour...", fg="blue")
            pages_info = self.extraire_texte_mise_en_page(self.fichier)
            self.save(pages_info, "Extrait")
            self.rapport.config(text="Traduction en cours...", fg="blue")
            count=0
            for page in pages_info:
                for info in page:
                    if "text" in info:
                        texte_traduit = self.traduire_texte_google(info["text"], self.langue_code)
                        if not texte_traduit:
                            texte_traduit = self.traduire_texte(info["text"], langue_dest=self.langue_code)
                        if texte_traduit:
                            info["text"] = texte_traduit
                        else:
                            info["text"] = "[Traduction Error]"
                            time.sleep(5)
                        count += 1
                        self.master.update()
                        self.rapport.config(text=f"Traduction en cours...\nVeuillez Patientez...\nCela peut prendre du temps !\ntexte traduit:{count}", fg="blue")
            self.save(pages_info, "Traduit")
            self.rapport.config(text="Creation du pdf en cour ...")
            self.master.update()
            self.creer_pdf(pages_info, f'{self.fichier}_Trad.pdf')
            time.sleep(10)
            self.rapport.config(text="")
            self.label_bienvenue.config(text="cliquer sur le bouton pour traduire\nune autre fichier.")
            self.fichier=""
            self.langue_code=""
            self.bouton_ouvrir.config(text="Choisir", bg="blue")
            self.master.update()

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
