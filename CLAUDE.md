# texta - cartextile.gr

Django 6.1, PostgreSQL (textadb), Bootstrap 5.3.8, δίγλωσσο el/en. Τοπικά: `workon fabric`.

## Κανόνες

- Πρώτα τοπικά, μετά στον server. Πριν από κάθε ανέβασμα: `python manage.py test sitecontent`.
- Οι πελάτες έχουν ρόλο «Διοίκηση»: αλλάζουν τα πάντα από το backoffice, χωρίς superuser και χωρίς Django admin.
- Δεν υπάρχει εγγραφή. Νέος χρήστης: `setup_roles --email`.
- 2FA υποχρεωτικό για όλους. Σύνδεση με email, όχι με συνθηματικό.
- Νέα φωτογραφία σελίδας: μπαίνει στο sitecontent/slots.py.
- Νέο κείμενο σελίδας: {% trans %} στο template και το ίδιο ακριβώς στο sitecontent/texts.py.
- Όποιο template έχει image_url, image_shade, image_attrs ή category_badge θέλει {% load sitecontent_tags %}, πάντα μετά το i18n.
- Μετά από νέο μοντέλο: `setup_roles`, για να πάρει ο ρόλος τα δικαιώματα.
- Το media δεν είναι στο git. Οι φωτογραφίες και τα κείμενα του πελάτη υπάρχουν μόνο στον server.

## Ανέβασμα στον server

Φάκελος /srv/apps/texta, venv textaenv, service texta, χρήστης texta.

- Απλή αλλαγή: `git pull` και `systemctl restart texta`.
- Με migration: πρώτα backup της βάσης, μετά migrate.
- Με αλλαγή σε static: collectstatic.
- Οι εντολές manage.py τρέχουν ως χρήστης texta με --settings=texta.prod, εκτός από το collectstatic που τρέχει ως root.

## Εκκρεμότητες

- Αγγλικά για τις οθόνες του backoffice, μόνο αν τα ζητήσει ο πελάτης.
- «Επικοινωνία για συνεργάτες»: μένει κλειδωμένο κείμενο, θέλει νέα μετάφραση για να ανοίξει.

## Προς συζήτηση με τον πελάτη

- Configurator: ανενεργός στο texta/urls.py, θέλει σωστές φωτογραφίες δειγμάτων.
- myDATA: ξεχωριστό έργο, με ξεχωριστή συμφωνία.
