from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from datetime import datetime
from abc import ABC, abstractmethod
import hashlib

app = Flask(__name__)
app.secret_key = 'votre_cle_secrete_ici_changez_la'


class Personne(ABC):
    _compteur = 1

    def __init__(self, nom, email, mot_de_passe):
        self.id = Personne._compteur
        Personne._compteur += 1
        self.nom = nom
        self.email = email
        self.mot_de_passe = hashlib.sha256(mot_de_passe.encode()).hexdigest()
        self.date_inscription = datetime.now()

    @abstractmethod
    def afficher_profil(self):
        pass

    def connexion(self, mot_de_passe):
        return self.mot_de_passe == hashlib.sha256(mot_de_passe.encode()).hexdigest()


class Utilisateur(Personne):
    def __init__(self, nom, email, mot_de_passe):
        super().__init__(nom, email, mot_de_passe)
        self.panier = []
        self.commandes = []

    def afficher_profil(self):
        return {
            'type': 'Utilisateur',
            'id': self.id,
            'nom': self.nom,
            'email': self.email
        }

    def ajouter_au_panier(self, livre, quantite=1):
        for item in self.panier:
            if item['livre'].id == livre.id:
                item['quantite'] += quantite
                return
        self.panier.append({'livre': livre, 'quantite': quantite})

    def passer_commande(self, info_livraison):
        if not self.panier:
            return None
        commande = Commande(self.id, self.panier.copy(), info_livraison)
        self.commandes.append(commande)
        self.panier = []
        return commande

    def ajouter_commentaire(self, livre, note, commentaire):
        avis = Avis(self.id, self.nom, livre.id, note, commentaire)
        livre.ajouter_avis(avis)
        return avis


class Administrateur(Personne):
    def __init__(self, nom, email, mot_de_passe):
        super().__init__(nom, email, mot_de_passe)

    def afficher_profil(self):
        return {
            'type': 'Administrateur',
            'id': self.id,
            'nom': self.nom,
            'email': self.email
        }

    def ajouter_livre(self, bibliotheque, titre, auteur, genre, prix, stock, image='12.png', description='',
                     print_length=0, language='English', publication_date='', publisher='', format_type='Paperback',
                     file_size='', page_flip=False, word_wise=False, enhanced_typesetting=False, accessibility=''):
        livre = Livre(titre, auteur, genre, prix, stock, image, description=description,
                     print_length=print_length, language=language, publication_date=publication_date,
                     publisher=publisher, format_type=format_type, file_size=file_size,
                     page_flip=page_flip, word_wise=word_wise, enhanced_typesetting=enhanced_typesetting,
                     accessibility=accessibility)
        bibliotheque.ajouter_livre(livre)
        return livre

    def supprimer_livre(self, bibliotheque, livre_id):
        return bibliotheque.supprimer_livre(livre_id)

    def modifier_livre(self, bibliotheque, livre_id, titre=None, auteur=None, genre=None, prix=None, stock=None, image=None, description=None,
                      print_length=None, language=None, publication_date=None, publisher=None, format_type=None,
                      file_size=None, page_flip=None, word_wise=None, enhanced_typesetting=None, accessibility=None):
        livre = bibliotheque.get_livre(livre_id)
        if livre:
            if titre is not None:
                livre.titre = titre
            if auteur is not None:
                livre.auteur = auteur
            if genre is not None:
                livre.genre = genre
            if prix is not None:
                livre.prix = prix
            if stock is not None:
                livre.stock = stock
            if image is not None:
                livre.image = image
            if description is not None:
                livre.description = description
            if print_length is not None:
                livre.print_length = print_length
            if language is not None:
                livre.language = language
            if publication_date is not None:
                livre.publication_date = publication_date
            if publisher is not None:
                livre.publisher = publisher
            if format_type is not None:
                livre.format_type = format_type
            if file_size is not None:
                livre.file_size = file_size
            if page_flip is not None:
                livre.page_flip = page_flip
            if word_wise is not None:
                livre.word_wise = word_wise
            if enhanced_typesetting is not None:
                livre.enhanced_typesetting = enhanced_typesetting
            if accessibility is not None:
                livre.accessibility = accessibility
            return True
        return False

    def ajouter_remise(self, bibliotheque, livre_id, discount_percentage):
        livre = bibliotheque.get_livre(livre_id)
        if livre:
            livre.discount_percentage = discount_percentage
            return True
        return False


class Livre:
    _compteur = 1

    def __init__(self, titre, auteur, genre, prix, stock=0, image='12.png', discount_percentage=0, description='',
                 print_length=0, language='English', publication_date='', publisher='', format_type='Paperback',
                 file_size='', page_flip=False, word_wise=False, enhanced_typesetting=False, accessibility=''):
        self.id = Livre._compteur
        Livre._compteur += 1
        self.titre = titre
        self.auteur = auteur
        self.genre = genre
        self.prix = prix
        self.stock = stock
        self.image = image
        self.discount_percentage = discount_percentage
        self.description = description
        self.print_length = print_length
        self.language = language
        self.publication_date = publication_date
        self.publisher = publisher
        self.format_type = format_type
        self.file_size = file_size
        self.page_flip = page_flip
        self.word_wise = word_wise
        self.enhanced_typesetting = enhanced_typesetting
        self.accessibility = accessibility
        self.avis = []

    def verifier_disponibilite(self):
        return self.stock > 0

    def mettre_a_jour_stock(self, quantite):
        self.stock += quantite
        if self.stock < 0:
            self.stock = 0

    def ajouter_avis(self, avis):
        self.avis.append(avis)

    def calculer_note_moyenne(self):
        if not self.avis:
            return 0
        return sum(a.note for a in self.avis) / len(self.avis)

    def prix_avec_remise(self):
        return self.prix * (1 - self.discount_percentage / 100)


class Avis:
    _compteur = 1

    def __init__(self, id_utilisateur, nom_utilisateur, id_livre, note, commentaire):
        self.id = Avis._compteur
        Avis._compteur += 1
        self.id_utilisateur = id_utilisateur
        self.nom_utilisateur = nom_utilisateur
        self.id_livre = id_livre
        self.note = note
        self.commentaire = commentaire
        self.date = datetime.now()


class Commande:
    _compteur = 1

    def __init__(self, id_utilisateur, panier, info_livraison):
        self.id = Commande._compteur
        Commande._compteur += 1
        self.id_utilisateur = id_utilisateur
        self.liste_livres = panier
        self.info_livraison = info_livraison
        self.date_commande = datetime.now()
        self.montant_total = self.calculer_total()
        self.statut = 'validee'

    def calculer_total(self):
        total = 0
        for item in self.liste_livres:
            total += item['livre'].prix_avec_remise() * item['quantite']
        return total

    def valider_commande(self):
        for item in self.liste_livres:
            item['livre'].mettre_a_jour_stock(-item['quantite'])
        return True


class Bibliotheque:
    def __init__(self, nom):
        self.nom = nom
        self.livres = {}
        self.utilisateurs = {}
        self.administrateurs = {}

    def ajouter_livre(self, livre):
        self.livres[livre.id] = livre

    def supprimer_livre(self, livre_id):
        if livre_id in self.livres:
            del self.livres[livre_id]
            return True
        return False

    def get_livre(self, livre_id):
        return self.livres.get(livre_id)

    def inscrire_utilisateur(self, utilisateur):
        self.utilisateurs[utilisateur.id] = utilisateur

    def inscrire_admin(self, admin):
        self.administrateurs[admin.id] = admin

    def get_utilisateur(self, user_id):
        return self.utilisateurs.get(user_id)

    def get_admin(self, admin_id):
        return self.administrateurs.get(admin_id)


# Initialisation de la bibliothèque
biblio = Bibliotheque("Ma Bibliothèque")

# Création du compte administrateur
admin = Administrateur("Admin", "admin@library.com", "admin123")
biblio.inscrire_admin(admin)

# Ajout des livres initiaux avec différentes images
admin.ajouter_livre(biblio, "the brothers karmazov", "Fiodor Dostoïevski", "roman", 15.99, 10, "brothersk.jpg", 
                    "The Brothers Karamazov is a Russian novel that explores the themes of free will, faith, and morality. This philosophical novel follows four brothers as they navigate complex personal struggles and spiritual crises in 19th century Russia. It remains one of the most influential works of world literature.",
                    print_length=796, language="English", publication_date="2021-05-15", publisher="Penguin Classics",
                    format_type="Paperback", file_size="", page_flip=True, word_wise=True, enhanced_typesetting=True, accessibility="")

admin.ajouter_livre(biblio, "the letters of Vincent van gogh", "Vincent Van Gogh", "letters", 14.99, 8, "VINCENT.jpg",
                    "If ever there was any doubt that Van Gogh's letters belong beside those great classics of artistic self-revelation, Cellini's autobiography and Delacroix's journal, this excellent edition dispels it. Few artists' letters are as self-revelatory as Vincent Van Gogh's, and the selection included here, spanning the whole of his artistic career, sheds light on every facet of the life and work of this complex and tortured man. The letters contradict the popular image of Van Gogh as an anti-social madman, showing instead that he was capable of great emotional and spiritual depths.",
                    print_length=560, language="English", publication_date="1998-03-01", publisher="Penguin Classics",
                    format_type="Paperback", file_size="7.5 MB", page_flip=True, word_wise=False, enhanced_typesetting=True, accessibility="Screen Reader")

admin.ajouter_livre(biblio, "Atomic Habits", "James Clear", "Psychology", 16.00, 12, "atomic.jpg",
                    "Atomic Habits reveals how tiny changes can lead to remarkable results. James Clear distills the most effective habits research and translates them into simple, practical steps you can master in a few hours. Whether you want to improve your productivity, financial security, relationships, or health, Atomic Habits delivers a proven framework for improving--every day.",
                    print_length=320, language="English", publication_date="2018-10-16", publisher="Avery",
                    format_type="Hardcover", file_size="5.2 MB", page_flip=True, word_wise=True, enhanced_typesetting=True, accessibility="Screen Reader")

admin.ajouter_livre(biblio, "bilal code شيفرة بلال", "ahmed khayri el oumari", "roman", 20.00, 5, "bilal.jpg",
                    "bilal code شيفرة بلال is an inspiring story that follows the journey of Bilal",
                    print_length=396, language="Arabic", publication_date="1998-09-01", publisher="Profile Books",
                    format_type="Paperback", file_size="6.8 MB", page_flip=False, word_wise=True, enhanced_typesetting=False, accessibility="")

admin.ajouter_livre(biblio, "les miserables", "Victor Hugo", "fiction", 15.00, 15, "miserables.jpg",
                    "Les Misérables is a French historical novel set in 19th century France. It follows the lives of several characters through the chaos of revolution and war. The story spans decades and explores themes of redemption, justice, love, and sacrifice against the backdrop of the French Revolution and the Napoleonic Wars.",
                    print_length=1462, language="English", publication_date="2019-07-20", publisher="Dover Publications",
                    format_type="Hardcover", file_size="9.1 MB", page_flip=True, word_wise=True, enhanced_typesetting=True, accessibility="Screen Reader")

admin.ajouter_livre(biblio, "1984", "George Orwell", "Dystopian Fiction", 12.99, 10, "1984.jpg",
                    "1984 is a dystopian social science fiction novel and cautionary tale about totalitarian control. It follows Winston Smith, a low-ranking member of the ruling Party in a society where privacy is non-existent and the state controls all information.",
                    print_length=328, language="English", publication_date="1948-06-08", publisher="Secker & Warburg",
                    format_type="Paperback", file_size="3.8 MB", page_flip=False, word_wise=True, enhanced_typesetting=False, accessibility="")

admin.ajouter_livre(biblio, "Harry Potter and the Goblet of Fire", "J.K. Rowling", "Fantasy", 14.99, 8, "harry.jpg",
                    "Harry Potter and the Goblet of Fire is the fourth book in the Harry Potter series. It follows Harry as he competes in the Triwizard Tournament, a dangerous magical competition between three schools.",
                    print_length=336, language="English", publication_date="2000-07-08", publisher="Bloomsbury",
                    format_type="Paperback", file_size="4.5 MB", page_flip=True, word_wise=False, enhanced_typesetting=True, accessibility="")

admin.ajouter_livre(biblio, "You Are Not Alone", "Greer Hendricks and Sarah Pekkanen", "Fiction", 16.00, 12, "youarenotalone.jpg",
                    "You Are Not Alone is a gripping psychological thriller that explores themes of isolation and connection. When a lonely woman receives mysterious invitations to exclusive events, she discovers a community that promises to transform her life. But nothing is quite what it seems in this suspenseful page-turner.",
                    print_length=336, language="English", publication_date="2022-03-01", publisher="Crown",
                    format_type="Hardcover", file_size="5.9 MB", page_flip=True, word_wise=True, enhanced_typesetting=True, accessibility="Screen Reader")

admin.ajouter_livre(biblio, "the idiot", "Fiodor Dostoïevski", "roman", 20.00, 5, "idiot.jpg",
                    "The Idiot is a masterpiece of Russian literature that challenges conventional morality through the character of Prince Myshkin, described as 'an idiot' by society for his unwavering goodness and honesty. Through his journey, Dostoïevski explores themes of virtue, beauty, and the tragic impossibility of innocence in a corrupt world.",
                    print_length=704, language="English", publication_date="2004-06-01", publisher="Penguin Classics",
                    format_type="Paperback", file_size="8.2 MB", page_flip=True, word_wise=True, enhanced_typesetting=True, accessibility="Screen Reader")

admin.ajouter_livre(biblio, "le petit prince", "Antoine de Saint-Exupéry", "Self-help", 15.00, 15, "petitprince.jpg",
                    "The Little Prince is a poetic tale about a young prince who travels the universe seeking wisdom and understanding. This beloved classic combines adventure with profound philosophical insights about life, love, friendship, and human nature. It remains one of the most translated and cherished books in the world.",
                    print_length=96, language="English", publication_date="2000-06-13", publisher="Harcourt",
                    format_type="Paperback", file_size="2.1 MB", page_flip=False, word_wise=False, enhanced_typesetting=True, accessibility="")

# Ajouter des avis de démonstration
livre_1 = biblio.get_livre(1)  # The Brothers Karamazov
if livre_1:
    avis_1 = Avis(1, "Romain", livre_1.id, 5, "Je suis tombé par hasard sur ce magasin d'informatique en cherchant un nouvel ordinateur portable, et je suis ravi de mon expérience ! Le personnel était incroyablement compétent et m'a guidé tout au long du processus de choix de l'appareil idéal pour mes besoins. Je recommande vivement !")
    livre_1.ajouter_avis(avis_1)

livre_2 = biblio.get_livre(3)  # Atomic Habits
if livre_2:
    avis_2 = Avis(2, "Marie", livre_2.id, 5, "Excellent livre ! Très pratique et facile à comprendre. Les conseils donnés sont vraiment utiles pour améliorer mon quotidien.")
    livre_2.ajouter_avis(avis_2)
    
livre_3 = biblio.get_livre(6)  # 1984
if livre_3:
    avis_3 = Avis(3, "Jean", livre_3.id, 4, "Captivant et profond. Une lecture incontournable pour ceux qui aiment la science-fiction dystopique.")
    livre_3.ajouter_avis(avis_3)

livre_4 = biblio.get_livre(7)  # Harry Potter
if livre_4:
    avis_4 = Avis(4, "Sophie", livre_4.id, 5, "Magique ! Une histoire fascinante qui captive du début à la fin. Parfait pour les enfants et les adultes.")
    livre_4.ajouter_avis(avis_4)

livre_5 = biblio.get_livre(5)  # Les Misérables
if livre_5:
    avis_5 = Avis(5, "Pierre", livre_5.id, 4, "Chef-d'œuvre littéraire. Une histoire épique qui émeut et inspire. À lire absolument !")
    livre_5.ajouter_avis(avis_5)


#    ROUTES   

@app.route('/')
def index():
    """Page d'accueil avec tous les livres"""
    livres = list(biblio.livres.values())
    # Get unique categories/genres
    categories = {}
    for livre in livres:
        if livre.genre not in categories:
            categories[livre.genre] = []
        categories[livre.genre].append(livre)
    
    # Sort books by rating for Trending section
    top_rated_books = sorted(livres, key=lambda livre: livre.calculer_note_moyenne(), reverse=True)[:5]
    
    # Collect all client reviews as dictionaries for JSON serialization
    tous_les_avis = []
    for livre in livres:
        for avis in livre.avis:
            tous_les_avis.append({
                'titre_livre': livre.titre,
                'nom_utilisateur': avis.nom_utilisateur,
                'note': avis.note,
                'commentaire': avis.commentaire
            })
    
    return render_template('index.html', livres=livres, categories=categories, top_rated_books=top_rated_books, avis_clients=tous_les_avis)


@app.route('/all_books')
def all_books():
    """Afficher tous les livres en grille"""
    livres = list(biblio.livres.values())
    return render_template('all_books.html', livres=livres)


@app.route('/category/<category_name>')
def browse_category(category_name):
    """Afficher les livres d'une catégorie spécifique"""
    livres = [livre for livre in biblio.livres.values() if livre.genre.lower() == category_name.lower()]
    
    if not livres:
        flash(f'Aucun livre trouvé dans la catégorie "{category_name}"', 'info')
        return redirect(url_for('index'))
    
    return render_template('category.html', category_name=category_name, livres=livres)


@app.route('/inscription', methods=['GET', 'POST'])
def inscription():
    """Inscription d'un nouveau utilisateur"""
    if request.method == 'POST':
        nom = request.form['nom']
        email = request.form['email']
        mot_de_passe = request.form['mot_de_passe']

        user = Utilisateur(nom, email, mot_de_passe)
        biblio.inscrire_utilisateur(user)

        flash('Inscription réussie! Vous pouvez maintenant vous connecter.', 'success')
        return redirect(url_for('connexion'))

    return render_template('inscription.html')


@app.route('/connexion', methods=['GET', 'POST'])
def connexion():
    """Connexion utilisateur ou administrateur"""
    if request.method == 'POST':
        email = request.form['email']
        mot_de_passe = request.form['mot_de_passe']

        # Vérification pour les utilisateurs
        for user in biblio.utilisateurs.values():
            if user.email == email and user.connexion(mot_de_passe):
                session['user_id'] = user.id
                session['user_type'] = 'utilisateur'
                flash(f'Bienvenue {user.nom}!', 'success')
                return redirect(url_for('index'))

        # Vérification pour les administrateurs
        for admin_user in biblio.administrateurs.values():
            if admin_user.email == email and admin_user.connexion(mot_de_passe):
                session['user_id'] = admin_user.id
                session['user_type'] = 'admin'
                flash(f'Bienvenue Admin {admin_user.nom}!', 'success')
                return redirect(url_for('admin_dashboard'))

        flash('Email ou mot de passe incorrect', 'error')

    return render_template('connexion.html')


@app.route('/deconnexion')
def deconnexion():
    """Déconnexion de l'utilisateur"""
    session.clear()
    flash('Vous êtes déconnecté', 'info')
    return redirect(url_for('index'))


@app.route('/recherche')
def recherche():
    """Recherche de livres par titre ou auteur"""
    terme = request.args.get('q', '')
    resultats = []

    if terme:
        resultats = [livre for livre in biblio.livres.values()
                     if terme.lower() in livre.titre.lower() or
                     terme.lower() in livre.auteur.lower()]

    return render_template('recherche.html', resultats=resultats, terme=terme)


@app.route('/livre/<int:livre_id>')
def detail_livre(livre_id):
    """Page détaillée d'un livre avec avis"""
    livre = biblio.get_livre(livre_id)
    if not livre:
        flash('Livre non trouvé', 'error')
        return redirect(url_for('index'))

    return render_template('details_livre.html', livre=livre)


@app.route('/ajouter_avis/<int:livre_id>', methods=['POST'])
def ajouter_avis(livre_id):
    """Ajouter un avis sur un livre"""
    if 'user_id' not in session or session.get('user_type') != 'utilisateur':
        flash('Vous devez être connecté pour ajouter un avis', 'error')
        return redirect(url_for('connexion'))

    user = biblio.get_utilisateur(session['user_id'])
    livre = biblio.get_livre(livre_id)

    if user and livre:
        note = int(request.form.get('note', 5))
        commentaire = request.form.get('commentaire', '')

        user.ajouter_commentaire(livre, note, commentaire)
        flash('Votre avis a été ajouté avec succès!', 'success')

    return redirect(url_for('detail_livre', livre_id=livre_id))


@app.route('/panier')
def panier():
    """Afficher le panier de l'utilisateur"""
    if 'user_id' not in session or session.get('user_type') != 'utilisateur':
        flash('Vous devez être connecté', 'error')
        return redirect(url_for('connexion'))

    user = biblio.get_utilisateur(session['user_id'])
    return render_template('panier.html', panier=user.panier if user else [])


@app.route('/ajouter_panier/<int:livre_id>')
def ajouter_panier(livre_id):
    """Ajouter un livre au panier et décrémenter le stock"""
    if 'user_id' not in session or session.get('user_type') != 'utilisateur':
        flash('Vous devez être connecté', 'error')
        return redirect(url_for('connexion'))

    user = biblio.get_utilisateur(session['user_id'])
    livre = biblio.get_livre(livre_id)

    if user and livre:
        if livre.stock > 0:
            user.ajouter_au_panier(livre)
            livre.mettre_a_jour_stock(-1)  # Décrémenter le stock immédiatement
            flash(f'"{livre.titre}" ajouté au panier', 'success')
        else:
            flash(f'"{livre.titre}" n\'est pas disponible', 'error')

    return redirect(request.referrer or url_for('index'))


@app.route('/ajouter_panier_ajax', methods=['POST'])
def ajouter_panier_ajax():
    """Ajouter un livre au panier via AJAX sans recharger la page"""
    if 'user_id' not in session or session.get('user_type') != 'utilisateur':
        return jsonify({'success': False, 'message': 'Vous devez être connecté'})

    data = request.get_json()
    livre_id = data.get('livre_id')
    
    user = biblio.get_utilisateur(session['user_id'])
    livre = biblio.get_livre(livre_id)

    if user and livre:
        if livre.stock > 0:
            user.ajouter_au_panier(livre)
            livre.mettre_a_jour_stock(-1)  # Décrémenter le stock immédiatement
            return jsonify({
                'success': True, 
                'message': f'"{livre.titre}" ajouté au panier',
                'new_stock': livre.stock
            })
        else:
            return jsonify({
                'success': False, 
                'message': f'"{livre.titre}" n\'est pas disponible',
                'new_stock': 0
            })
    
    return jsonify({'success': False, 'message': 'Erreur lors de l\'ajout au panier'})

# Ajouter cette route dans app.py après la route /ajouter_panier_ajax

@app.route('/retirer_panier/<int:livre_id>')
def retirer_panier(livre_id):
    """Retirer un livre du panier et restaurer le stock"""
    if 'user_id' not in session or session.get('user_type') != 'utilisateur':
        flash('Vous devez être connecté', 'error')
        return redirect(url_for('connexion'))

    user = biblio.get_utilisateur(session['user_id'])
    livre = biblio.get_livre(livre_id)

    if user and livre:
        # Trouver l'item dans le panier
        for item in user.panier:
            if item['livre'].id == livre_id:
                # Restaurer le stock
                livre.mettre_a_jour_stock(item['quantite'])
                # Retirer du panier
                user.panier.remove(item)
                flash(f'"{livre.titre}" retiré du panier', 'success')
                break
        else:
            flash('Livre non trouvé dans le panier', 'error')
    
    return redirect(url_for('panier'))


@app.route('/retirer_panier_ajax', methods=['POST'])
def retirer_panier_ajax():
    """Retirer un livre du panier via AJAX - Décrémente la quantité ou supprime complètement"""
    if 'user_id' not in session or session.get('user_type') != 'utilisateur':
        return jsonify({'success': False, 'message': 'Vous devez être connecté'})

    data = request.get_json()
    livre_id = data.get('livre_id')
    decrement = data.get('decrement', False)  # Paramètre pour décrémenter au lieu de supprimer
    
    user = biblio.get_utilisateur(session['user_id'])
    livre = biblio.get_livre(livre_id)

    if user and livre:
        # Trouver l'item dans le panier
        for item in user.panier:
            if item['livre'].id == livre_id:
                if decrement:
                    # Décrémenter la quantité par 1
                    item['quantite'] -= 1
                    # Restaurer 1 unité au stock
                    livre.mettre_a_jour_stock(1)
                    
                    if item['quantite'] <= 0:
                        # Si quantité atteint 0, retirer l'article du panier
                        user.panier.remove(item)
                        message = f'"{livre.titre}" retiré du panier'
                        remaining_quantity = 0
                        price_per_unit = 0
                        item_subtotal = 0
                    else:
                        message = f'Quantité de "{livre.titre}" réduite à {item["quantite"]}'
                        remaining_quantity = item['quantite']
                        price_per_unit = livre.prix_avec_remise()
                        item_subtotal = price_per_unit * remaining_quantity
                else:
                    # retirer complètement l'article
                    livre.mettre_a_jour_stock(item['quantite'])
                    user.panier.remove(item)
                    message = f'"{livre.titre}" retiré du panier'
                    remaining_quantity = 0
                    price_per_unit = 0
                    item_subtotal = 0
                
                # Calculer le nouveau total
                total = sum(i['livre'].prix_avec_remise() * i['quantite'] for i in user.panier)
                
                return jsonify({
                    'success': True,
                    'message': message,
                    'new_total': total,
                    'panier_count': len(user.panier),
                    'remaining_quantity': remaining_quantity,
                    'price_per_unit': price_per_unit,
                    'item_subtotal': item_subtotal
                })
        
        return jsonify({'success': False, 'message': 'Livre non trouvé dans le panier'})
    
    return jsonify({'success': False, 'message': 'Erreur lors de la suppression'})

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    """Page de paiement avec informations de livraison"""
    if 'user_id' not in session or session.get('user_type') != 'utilisateur':
        flash('Vous devez être connecté', 'error')
        return redirect(url_for('connexion'))

    user = biblio.get_utilisateur(session['user_id'])

    if not user.panier:
        flash('Votre panier est vide', 'error')
        return redirect(url_for('panier'))

    if request.method == 'POST':
        info_livraison = {
            'nom_complet': request.form.get('nom_complet'),
            'adresse': request.form.get('adresse'),
            'ville': request.form.get('ville'),
            'code_postal': request.form.get('code_postal'),
            'telephone': request.form.get('telephone'),
            'notes': request.form.get('notes', '')
        }

        commande = user.passer_commande(info_livraison)
        if commande:
            flash(f'Commande #{commande.id} passée! Total: {commande.montant_total:.2f} DH ', 'success')
            return redirect(url_for('confirmation_commande', commande_id=commande.id))

    return render_template('checkout.html', panier=user.panier)


@app.route('/confirmation/<int:commande_id>')
def confirmation_commande(commande_id):
    """Page de confirmation de commande"""
    if 'user_id' not in session:
        return redirect(url_for('connexion'))

    user = biblio.get_utilisateur(session['user_id'])
    commande = None

    for cmd in user.commandes:
        if cmd.id == commande_id:
            commande = cmd
            break

    if not commande:
        flash('Commande non trouvée', 'error')
        return redirect(url_for('index'))

    return render_template('confirmation.html', commande=commande)


@app.route('/profil')
def profil():
    """Page de profil de l'utilisateur"""
    if 'user_id' not in session or session.get('user_type') != 'utilisateur':
        flash('Vous devez être connecté', 'error')
        return redirect(url_for('connexion'))

    user = biblio.get_utilisateur(session['user_id'])
    return render_template('profil.html', user=user)


#    ROUTES ADMINISTRATEUR   

@app.route('/admin/dashboard')
def admin_dashboard():
    """Dashboard administrateur"""
    if 'user_id' not in session or session.get('user_type') != 'admin':
        flash('Accès réservé aux administrateurs', 'error')
        return redirect(url_for('index'))

    livres = list(biblio.livres.values())
    return render_template('admin_dashboard.html', livres=livres)


@app.route('/admin/ajouter_livre', methods=['GET', 'POST'])
def admin_ajouter_livre():
    """Ajouter un nouveau livre (admin)"""
    if 'user_id' not in session or session.get('user_type') != 'admin':
        flash('Accès réservé aux administrateurs', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        try:
            admin_user = biblio.get_admin(session['user_id'])

            titre = request.form.get('titre', '').strip()
            auteur = request.form.get('auteur', '').strip()
            genre = request.form.get('genre', '').strip()
            prix = float(request.form.get('prix', 0))
            stock = int(request.form.get('stock', 0))
            image = request.form.get('image', '12.png').strip()
            description = request.form.get('description', '').strip()
            print_length = int(request.form.get('print_length', 0))
            language = request.form.get('language', 'English').strip()
            publication_date = request.form.get('publication_date', '').strip()
            publisher = request.form.get('publisher', '').strip()
            format_type = request.form.get('format_type', 'Paperback').strip()
            file_size = request.form.get('file_size', '').strip()
            page_flip = request.form.get('page_flip') == 'on'
            word_wise = request.form.get('word_wise') == 'on'
            enhanced_typesetting = request.form.get('enhanced_typesetting') == 'on'
            accessibility = request.form.get('accessibility', '').strip()

            if not titre or not auteur or not genre:
                flash('Tous les champs sont obligatoires', 'error')
                return render_template('admin_ajouter_livre.html')

            if prix <= 0 or stock < 0:
                flash('Prix et stock doivent être valides', 'error')
                return render_template('admin_ajouter_livre.html')

            livre = admin_user.ajouter_livre(biblio, titre, auteur, genre, prix, stock, image, description,
                                           print_length, language, publication_date, publisher, format_type,
                                           file_size, page_flip, word_wise, enhanced_typesetting, accessibility)
            flash(f'Livre "{livre.titre}" ajouté avec succès!', 'success')
            return redirect(url_for('admin_dashboard'))
        except ValueError:
            flash('Erreur: Prix ou stock invalide', 'error')
        except Exception as e:
            flash(f'Erreur lors de l\'ajout: {str(e)}', 'error')

    return render_template('admin_ajouter_livre.html')


@app.route('/admin/supprimer_livre/<int:livre_id>')
def admin_supprimer_livre(livre_id):
    """Supprimer un livre (admin)"""
    if 'user_id' not in session or session.get('user_type') != 'admin':
        flash('Accès réservé aux administrateurs', 'error')
        return redirect(url_for('index'))

    admin_user = biblio.get_admin(session['user_id'])
    if admin_user.supprimer_livre(biblio, livre_id):
        flash('Livre supprimé avec succès', 'success')
    else:
        flash('Erreur lors de la suppression', 'error')

    return redirect(url_for('admin_dashboard'))


@app.route('/admin/modifier_livre/<int:livre_id>', methods=['GET', 'POST'])
def admin_modifier_livre(livre_id):
    """Modifier un livre (admin)"""
    if 'user_id' not in session or session.get('user_type') != 'admin':
        flash('Accès réservé aux administrateurs', 'error')
        return redirect(url_for('index'))

    livre = biblio.get_livre(livre_id)
    if not livre:
        flash('Livre non trouvé', 'error')
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        try:
            admin_user = biblio.get_admin(session['user_id'])

            titre = request.form.get('titre', '').strip()
            auteur = request.form.get('auteur', '').strip()
            genre = request.form.get('genre', '').strip()
            prix = float(request.form.get('prix', 0))
            stock = int(request.form.get('stock', 0))
            image = request.form.get('image', '').strip()
            description = request.form.get('description', '').strip()
            print_length = int(request.form.get('print_length', 0)) if request.form.get('print_length') else 0
            language = request.form.get('language', 'English').strip()
            publication_date = request.form.get('publication_date', '').strip()
            publisher = request.form.get('publisher', '').strip()
            format_type = request.form.get('format_type', 'Paperback').strip()
            file_size = request.form.get('file_size', '').strip()
            page_flip = request.form.get('page_flip') == 'on'
            word_wise = request.form.get('word_wise') == 'on'
            enhanced_typesetting = request.form.get('enhanced_typesetting') == 'on'
            accessibility = request.form.get('accessibility', '').strip()

            if not titre or not auteur or not genre:
                flash('Tous les champs sont obligatoires', 'error')
                return render_template('admin_modifier_livre.html', livre=livre)

            if prix <= 0 or stock < 0:
                flash('Prix et stock doivent être valides', 'error')
                return render_template('admin_modifier_livre.html', livre=livre)

            if admin_user.modifier_livre(biblio, livre_id, titre, auteur, genre, prix, stock, image, description,
                                        print_length, language, publication_date, publisher, format_type,
                                        file_size, page_flip, word_wise, enhanced_typesetting, accessibility):
                flash(f'Livre "{titre}" modifié avec succès!', 'success')
                return redirect(url_for('admin_dashboard'))
            else:
                flash('Erreur lors de la modification', 'error')
        except ValueError:
            flash('Erreur: Prix ou stock invalide', 'error')
        except Exception as e:
            flash(f'Erreur lors de la modification: {str(e)}', 'error')

    return render_template('admin_modifier_livre.html', livre=livre)


@app.route('/admin/ajouter_remise/<int:livre_id>', methods=['GET', 'POST'])
def admin_ajouter_remise(livre_id):
    """Ajouter une remise à un livre (admin)"""
    if 'user_id' not in session or session.get('user_type') != 'admin':
        flash('Accès réservé aux administrateurs', 'error')
        return redirect(url_for('index'))

    livre = biblio.get_livre(livre_id)
    if not livre:
        flash('Livre non trouvé', 'error')
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        try:
            admin_user = biblio.get_admin(session['user_id'])
            discount_percentage = float(request.form.get('discount_percentage', 0))

            if discount_percentage < 0 or discount_percentage > 100:
                flash('La remise doit être entre 0 et 100%', 'error')
                return render_template('admin_ajouter_remise.html', livre=livre)

            if admin_user.ajouter_remise(biblio, livre_id, discount_percentage):
                flash(f'Remise de {discount_percentage}% ajoutée au livre "{livre.titre}"!', 'success')
                return redirect(url_for('admin_dashboard'))
            else:
                flash('Erreur lors de l\'ajout de la remise', 'error')
        except ValueError:
            flash('Erreur: Pourcentage invalide', 'error')
        except Exception as e:
            flash(f'Erreur lors de l\'ajout de la remise: {str(e)}', 'error')

    return render_template('admin_ajouter_remise.html', livre=livre)


if __name__ == '__main__':
    app.run(debug=True)