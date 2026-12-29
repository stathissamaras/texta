# texta - cartextile.gr

Django 6.1, PostgreSQL (textadb), Bootstrap 5.3.8, δίγλωσσο el/en. Τοπικά: `workon fabric`.
Server: /srv/apps/texta, venv textaenv, texta.service.

## Κανόνες
- Πρώτα τοπικά, μετά στον server.
- Ο πελάτης έχει ρόλο «Διοίκηση»: αλλάζει τα πάντα από το backoffice, χωρίς superuser και χωρίς Django admin.
- 2FA υποχρεωτικό για όλους.
- Νέα φωτογραφία σελίδας: μπαίνει στο sitecontent/slots.py.
- Νέο κείμενο σελίδας: {% trans %} στο template και το ίδιο ακριβώς στο sitecontent/texts.py.
- Το sitecontent_tags φορτώνεται πάντα μετά το i18n.
- Μετά από νέο μοντέλο: python manage.py setup_roles.

## Εκκρεμότητες με σειρά
1. Φωτογραφίες που λείπουν από το backoffice: φόντο τεχνογνωσίας, φόντο κάτω μέρους και φόντο «Καλέστε μας τώρα!» στις σελίδες ειδών, πλαίσιο υποστήριξης στο μενού, 4 στρογγυλά δείγματα στην αρχική.
2. Σμίκρυνση των 6 βαριών φωτογραφιών κατηγοριών (1,7-3 MB).
3. Αγγλικά στο locale: makemessages, μεταφράσεις, compilemessages.
4. Δοκιμή ως πελάτης με δεύτερο email: setup_roles --email. Να μην ανοίγει το Django admin.
5. Ανέβασμα στον server:
   - backup βάσης και media
   - git pull, pip install -r requirements.txt
   - migrate, createcachetable, setup_roles, import_swatches, collectstatic
   - έλεγχος: email superuser, django_site id 16, nginx client_max_body_size 25M και X-Real-IP
   - restart texta.service
6. Email του πελάτη για τον λογαριασμό του.

## Προς συζήτηση με τον πελάτη
- Configurator: ανενεργός στο texta/urls.py, θέλει σωστές φωτογραφίες δειγμάτων.
- myDATA: ξεχωριστό έργο, με ξεχωριστή συμφωνία.