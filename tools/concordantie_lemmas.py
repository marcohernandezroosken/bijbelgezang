#!/usr/bin/env python3
"""Eenmalig (of na een wijziging van de Griekse teksten): het lemma van elk Grieks woord, voor de volledige
concordantie (concordantie_vol.py). Zonder AI: alleen gepubliceerde lemmalijsten en vergelijking van woordvormen.

Gebruik: python3 tools/concordantie_lemmas.py <map met de bronnen>
  <map>/lxx     github.com/eliranwong/LXX-Rahlfs-1935      Rahlfs 1935 per woord met lemma; de lemma's zijn die van het
                Open Scriptures Septuagint Project (CC BY 4.0), een correctie op de CCAT-lemma's. Alleen lokaal gebruikt:
                de tekst van Rahlfs komt NIET in de repo of op de site.
  <map>/lsj     github.com/helmadik/shortdefs              korte omschrijvingen (Logeion/Perseus)
  <map>/dodson  github.com/biblicalhumanities/Dodson-Greek-Lexicon   idem voor het NT (publiek domein)
  <map>/cltk    github.com/cltk/grc_models_cltk            woordvormen -> lemma, klassiek Grieks (MIT)

Uitvoer:
  bronnen/grieks/lemma/<slug>.txt   regel voor regel gelijk aan bronnen/grieks/<lxx|nt>/<slug>.txt: `c:v<TAB>lemma ...`,
                                    één lemma per woord; `-` = geen woord (gat in Enoch), `=vorm` = geen lemma gevonden
                                    (de concordantie zet dat woord dan onder zijn eigen vorm). Mag met de hand worden verbeterd.
  bronnen/grieks/lemma/_rahlfs.tsv  plaatsen die alleen in de tekst van Rahlfs staan: `lemma<TAB>boek c:v boek c:v ...`
  bronnen/grieks/lemma/_woorden.tsv `lemma<TAB>korte Engelse omschrijving<TAB>bron (D/L)<TAB>andere spellingen`

Werkwijze per woord van Brentons Grieks: (1) het boek wordt woord voor woord naast Rahlfs gelegd; een gelijk woord op
dezelfde plaats krijgt het lemma van Rahlfs; (2) anders de woordvorm in Rahlfs en Nestle 1904, eerst met en dan zonder accenten;
(3) een vrijwel gelijk woord op dezelfde plaats (andere spelling); (4) spellingvarianten; (5) de klassieke lijst van CLTK;
(6) geen lemma. Nestle 1904 heeft al lemma's. Enoch staat niet in Rahlfs en gaat door stap 2, 4, 5 en 6.
"""
import ast
import collections
import difflib
import glob
import os
import re
import sys
import unicodedata
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GR = os.path.join(HERE, 'bronnen', 'grieks')
UIT = os.path.join(GR, 'lemma')

RAHLFS = dict(x.split(':') for x in (
    'Gen:genesis Exod:exodus Lev:leviticus Num:numeri Deut:deuteronomium JoshB:jozua JudgB:richteren Ruth:ruth 1Sam:1-samuel '
    '2Sam:2-samuel 1Kgs:1-koningen 2Kgs:2-koningen 1Chr:1-kronieken 2Chr:2-kronieken 1Esdr:1-esdras 2Esdr:2-esdras Esth:esther '
    'Jdt:judit TobBA:tobit 1Macc:1-makkabeeen 2Macc:2-makkabeeen 3Macc:3-makkabeeen 4Macc:4-makkabeeen Ps:psalmen Prov:spreuken '
    'Eccl:prediker Song:hooglied Job:job Wis:wijsheid Sir:sirach Hos:hosea Mic:micha Amos:amos Joel:joel Jonah:jona Obad:obadja '
    'Nah:nahum Hab:habakuk Zeph:sefanja Hag:haggai Zech:zacharia Mal:maleachi Isa:jesaja Jer:jeremia Bar:baruch '
    'EpJer:brief-van-jeremia Lam:klaagliederen Ezek:ezechiel DanTh:daniel SusTh:susanna BelTh:bel '
    'JoshA:jozua JudgA:richteren TobS:tobit DanOG:daniel SusOG:susanna BelOG:bel').split())

# ---- verbeteringen op de lemmalijst: "fout>goed" (typefouten, verbogen vormen als lemma, dubbele lemma's) ----
SAMEN = """
μου>ἐγώ ἐμοῦ>ἐγώ μοι>ἐγώ ἐμοί>ἐγώ μέ>ἐγώ ἐμέ>ἐγώ ἡμεῖς>ἐγώ ἡμῶν>ἐγώ ἡμῖν>ἐγώ ἡμᾶς>ἐγώ καϊἐμός>κἀγώ
σοῦ>σύ σου>σύ σοί>σύ σοι>σύ σέ>σύ σε>σύ ὑμεῖς>σύ ὑμῶν>σύ ὑμῖν>σύ ὑμᾶς>σύ τοῦτο>οὗτος ἤμην>εἰμί δʹ>δέ Μεθ>μετά
Χριστός>χριστός τὶς>τις ὥς>ὡς τέ>τε οὕτω>οὕτως φάγω>ἐσθίω ἀποθνήσκω>ἀποθνῄσκω θνήσκω>θνῄσκω τεθνήκω>θνῄσκω
ἀνταποθνήσκω>ἀνταποθνῄσκω ἐναποθνήσκω>ἐναποθνῄσκω συναποθνήσκω>συναποθνῄσκω προαποθνήσκω>προαποθνῄσκω
σώζω>σῴζω διασώζω>διασῴζω ἀνασώζω>ἀνασῴζω ζωοποιέω>ζῳοποιέω ζωογονέω>ζῳογονέω ἐρέω>εἶπον ἐνώπιος>ἐνώπιον ἅπτομαι>ἅπτω
δεικνύω>δείκνυμι χῆρος>χήρα πλήθω>πίμπλημι μνάομαι>μιμνῄσκω μιμνήσκω>μιμνῄσκω ἀναμιμνήσκω>ἀναμιμνῄσκω
ὑπομιμνήσκω>ὑπομιμνῄσκω κρείσσων>κρείττων κρεῖσσον>κρείττων κοιμάω>κοιμάομαι χρύσεος>χρυσοῦς ἀργύρεος>ἀργυροῦς
χάλκεος>χαλκοῦς χάλκειος>χαλκοῦς σιδήρεος>σιδηροῦς ἑτοίμος>ἕτοιμος προερέω>προλέγω ἐπαγγέλλω>ἐπαγγέλλομαι γεύω>γεύομαι
ἀμφότερος>ἀμφότεροι ψεύδω>ψεύδομαι σέβομαι>σέβω δάκρυ>δάκρυον ὀσφύς>ὀσφῦς ἀποκαθιστάνω>ἀποκαθίστημι ἑλκύω>ἕλκω εἵλκω>ἕλκω
ἕκλω>ἕλκω διατίθεμαι>διατίθημι στρώννυμι>στρωννύω λάθρα>λάθρᾳ ἔθω>εἴωθα συνείδω>σύνοιδα στείρος>στεῖρα
τὸ_ἐναντίον>τοὐναντίον χθές>ἐχθές ζωννύω>ζώννυμι Ὦ>ὦ μεγιστᾶνες>μεγιστάν Κρῆτες>Κρής
περιλείπομαι>περιλείπω στρατία>στρατιά Βόες>βοῦς σάρδιος>σάρδιον βδελύσσω>βδελύσσομαι ἐβδελύσσω>βδελύσσομαι ἐμπρήθω>ἐμπίπρημι
ἀντίλημψις>ἀντίληψις λῆμψις>λῆψις νουμηνία>νεομηνία πότερος>πότερον χειμάρρους>χείμαρρος κατανύσσω>κατανύσσομαι
ἐξολοθρεύω>ἐξολεθρεύω ἀμύνω>ἀμύνομαι ἐννεός>ἐνεός ὑπερεῖδον>ὑπεροράω ἐπεῖδον>ἐφοράω ἀντικρύ>ἄντικρυς ἀντικρύς>ἄντικρυς
πειράω>πειράομαι ἄρκτος>ἄρκος μασσάομαι>μασάομαι σάπφειρος>σάπφιρος προσποιέω>προσποιέομαι εἴδω>οἶδα
ὀπτάνομαι>ὁράω ὄψομαι>ὁράω ὀρύττω>ὀρύσσω ἐγκρατέω>ἐγκρατής ἐνδόσθιον>ἐνδόσθια χαρμοσύνη>χαρμόσυνος ἐξόδιος>ἐξόδιον
ἐπαρυστρίδας>ἐπαρυστρίς Μαγδώλου>Μάγδωλος ασηρωθ>Ασηρωθ λευείτης>Λευΐτης Πικράν>πικρός Φερεζαίου>Φερεζαῖος θεραφις>θεραφιν
Ιωναθα>Ιωναθαν Γαλααδίτιδος>Γαλααδῖτις Γαλααδῖτιν>Γαλααδῖτις ἐπάνωθε>ἐπάνωθεν Σῶσον>σῴζω κατόπισθε>κατόπισθεν
κατεναντίος>κατεναντίον Θηρία>θηρίον Αζαριου>Ἀζαρίας μαχιρ>Μαχιρ Σεδεκιου>Σεδεκίας Σεδεκια>Σεδεκίας Κονιορτόν>κονιορτός
χεττιιν>Χεττιιν ιαμιν>Ιαμιν βενιαμιν>Βενιαμίν Χελκια>Χελκιας Χελκιος>Χελκιας τηγάνος>τήγανον γεδωρ>Γεδωρ Διακοπή>διακοπή
Σύρων>Σύρος εὑρίσκε>εὑρίσκω ἐμεγαλύνθω>μεγαλύνω Μιχαια>Μιχαιας Οχοζιαν>Οχοζιας Μήδων>Μῆδος Μήδης>Μῆδος θρηνηέω>θρηνέω
Γεδδουρ>γεδδουρ Αγγαιου>Ἁγγαῖος ἐπιθυμητά>ἐπιθυμητός ἐπιθυμητή>ἐπιθυμητός ἔρημα>ἔρημος Φασεκ>φασεκ φασεχ>φασεκ
ἀμμανείτης>Αμμανίτης Αμμανείτης>Αμμανίτης Τωβιαν>Τωβιας Σαβι>σαβι ἐκκράζω>κράζω Αμαδαθου>Αμαδαθος Σκύθαι>Σκύθης
θεμέλιον>θεμέλιος σκευή>σκεῦος ῥύω>ῥύομαι Ευαν>Εὕα θέλης>θέλω Μηδίας>Μηδία Μηδίαν>Μηδία Μηδεία>Μηδία ῥίτωω>ῥίπτω
ῥιπτέω>ῥίπτω Τωβιν>Τωβιθ Ιεροσολύμος>Ἱεροσόλυμα ἐλέφαντας>ἐλέφας ἀντίοχος>Ἀντίοχος Ἀντίοχον>Ἀντίοχος ποτόν>πότος
πυρίζω>ἐμπυρίζω Εὐπάτορα>Εὐπάτωρ Γαριζει>Γαριζιν φορά>ἐφοράω Χάρακα>χάραξ ὑπερήφονος>ὑπερήφανος Ἰωνάν>Ἰωνᾶς
σύνολον>σύνολος ἐγκατάλειιμα>ἐγκατάλειμμα ἔγγιστα>ἐγγύς σαουλ>Σαούλ Σοδομων>Σόδομα στρερέω>στερεόω ἐξαίσος>ἐξαίσιος
Ἐλεισαῖε>Ελισαιε Ἰωσείας>Ἰωσίας Ὀζείας>Ὀζίας μοιχάω>μοιχάομαι ισραηλ>Ἰσραήλ πρέσβις>πρέσβυς χαλάζη>χάλαζα Ἀνατολή>ἀνατολή
χιόνα>χιών Λαισα>Λαις Γωζα>Γωζαν ἐλαίαν>ἐλαία Λίβευς>Λίβυες Εζεκιου>Ἑζεκίας Ναθανιου>Ναθανιας Ναβουζαρδας>Ναβουζαρδαν
Μαασαις>Μαασαιας ἐνήδρευσαν>ἐνεδρεύω θυγατράσιν>θυγάτηρ καλώς>καλῶς πώς>πως ταχύ>ταχύς ἐχθρία>ἔχθρα
καταράω>καταράομαι ἡψήθη>ἕψω ἐμάκρυναν>μακρύνω ἐβάρυναν>βαρύνω ἔλαμψαν>λάμπω ᾠκοδομέω>οἰκοδομέω γαυριόω>γαυριόομαι
ἀγαπέω>ἀγαπάω ἐνεχυράσαι>ἐνεχυράζω ζνλόω>ζηλόω τεράσσω>ταράσσω πρώσωπον>πρόσωπον σταθμπόω>σταθμόω θυαμαστόω>θαυμαστόω
ὥδωρ>ὕδωρ ἐκυρεύω>ἀκυρόω διοἰκέω>διοικέω τρώγλν>τρώγλη σχίσμν>σχισμή μύλν>μύλη ἐξοκή>ἐξοχή ἀλάσσω>ἐλαττόω ἐλάσσω>ἐλαττόω
χοεύς>χοῦς προσεῖπον>προσλέγω ψάλω>ψάλλω δοῦλον>δοῦλος πείνη>πεινάω ἐξίπταμαι>ἐκπέτομαι στεφάνω>στεφανόω
ἐγκώμιονς>ἐγκώμιον ἐργάζο>ἐργάζομαι ἐργέω>ἀργέω γνωστέος>γνωστέον πλημμηλέω>πλημμελέω ἀρέσω>ἀρέσκω εὐθής>εὐθύς
ἥττον>ἥσσων ἧττον>ἥσσων σκέπης>σκέπη παλάθης>παλάθη σανίδος>σανίς ἁμαρία>ἁμαρτία
οἰκτείρω>οἰκτίρω ὑπάρχοντα>ὑπάρχω μείζων>μέγας μακρότερον>μακρός τάχιστα>ταχύς κάλλιον>καλός καλλίον>καλός
βουλόλιον>βουκόλιον σαλωμών>Σαλωμών διαπέταμαι>διαπέτομαι πέταμαι>πέτομαι ἀνίπταμαι>ἀναπέτομαι
Γενναίος>γενναῖος Ἕσπερος>ἕσπερος Κασία>κασία Κατόρθωσις>κατόρθωσις Εὐεργέτης>εὐεργέτης Ἔνατος>ἔνατος Σορος>σορός
Χαλαζα>χάλαζα Αφαιρεμα>ἀφαίρεμα Ασμα>ᾆσμα Αυλων>αὐλών φιλομήτωρ>Φιλομήτωρ ἑλληνικός>Ἑλληνικός ἰταβύριον>Ἰταβύριον
ηʹ>ἤ σαλαμιν>Σαλαμιν χαβραθα>Χαβραθα χερεθθι>Χερεθθι φελεθθι>Φελεθθι ισανα>Ισανα
ἀποτίννυμι>ἀποτίνω τέλεος>τέλειος ἀντέπω>ἀντιλέγω ἀντεῖπον>ἀντιλέγω ἴσνος>ἴχνος
Εὖα>Εὕα ἑπτάκι>ἑπτάκις μεστόομαι>μεστόω στρατοπεδία>στρατοπεδεία
καταρράσσω>καταράσσω χαριτόομαι>χαριτόω ζυμοῦσθαι>ζυμόω ὀπτάνω>ὁράω συμμάχομαι>συμμαχέω ἀπόλλω>ἀπόλλυμι θυμιόω>θυμιάω
θυμιάζω>θυμιάω ἐκριπτέω>ἐκρίπτω σκιρτέω>σκιρτάω ταπεινάω>ταπεινόω ῥηγνύω>ῥήγνυμι ζευγνύω>ζεύγνυμι ἀναζευγνύω>ἀναζεύγνυμι
κεραννύω>κεράννυμι πάλλομαι>πάλλω φύρομαι>φύρω πονηρεύω>πονηρεύομαι ὠχέω>οἴχομαι διώχω>διώκω
μισθέω>μισθόω χειρέω>χείρων χαίνω>χάσκω ἁμαξα>ἅμαξα ὑαίνης>ὕαινα θεραπαίνης>θεράπαινα μύλωνος>μυλών θῖνας>θίς
χνοῦν>χνοῦς σκεπάρνῳ>σκέπαρνον σκεπάρνον>σκέπαρνον κατάφοβοι>κατάφοβος χρεοφειλέτου>χρεοφειλέτης χορεύουσαι>χορεύω
καταδέσμους>κατάδεσμος ἔξεστι>ἔξεστιν ἱππάζω>ἱππάζομαι εὐρωτία>εὐρωτιάω παραλίαν>παράλιος σκληρίαν>σκληρία
γίγνομαι>γίνομαι ἐπιγίγνομαι>ἐπιγίνομαι προγίγνομαι>προγίνομαι συγγίγνομαι>συγγίνομαι παραγίγνομαι>παραγίνομαι
περιγίγνομαι>περιγίνομαι γιγνώσκω>γινώσκω ἀναγιγνώσκω>ἀναγινώσκω ἐπιγιγνώσκω>ἐπιγινώσκω διαγιγνώσκω>διαγινώσκω ἐθέλω>θέλω
ἀνοίγνυμι>ἀνοίγω ἀείδω>ᾄδω φθίω>φθίνω πρόχοος>προχοῦς χροιά>χρόα οὔτις>οὔτε μείρομαι>εἱμαρμένη συντελειόω>συντέλεια
σαβαώθ>Σαβαώθ Χερούβ>χερούβ βαμα>Βαμα νασιβ>Νασιβ ἐγκαινίοις>ἐγκαίνια τριχίνας>τρίχινος τιτάν>Τιτάν Τιτᾶνες>Τιτάν
"""
# woordvormen (met accent) die in de lijst bij een verkeerd lemma staan
VORM = {'πότον': 'πότος', 'ἔξοισον': 'ἐκφέρω', 'εὐθέως': 'εὐθέως', 'λάθρᾳ': 'λάθρᾳ', 'ἐφορᾷ': 'ἐφοράω'}
TOKFIX = {('Job', '41', '20', 'χάλκειον'): 'χαλκοῦς', ('Isa', '9', '10', 'ἐπανιστανομένους'): 'ἐπανίστημι',
          ('1Macc', '8', '28', 'συμμαχοῦσιν'): 'συμμαχέω', ('2Macc', '8', '24', 'συμμάχου'): 'σύμμαχος',
          ('3Macc', '7', '6', 'συμμαχοῦντα'): 'συμμαχέω', ('1Macc', '3', '12', 'πολεμῶν'): 'πολεμέω',
          ('4Macc', '4', '22', 'πολεμῶν'): 'πολεμέω', ('PsSol', '2', '24', 'ζήλει'): 'ζῆλος', ('Ps', '36', '1', 'ζήλου'): 'ζηλόω',
          ('Ezek', '26', '12', 'ἐπιθυμητοὺς'): 'ἐπιθυμητός'}

# Woorden van Brenton/Enoch die in geen lijst staan of er verkeerd in staan: drukfouten in het digitale bestand en losse vormen
HAND = dict(x.split('>') for x in '''ἐπιτοαυτὸ>ἐπιτοαυτό ἔγρηγορος>ἐγρήγορος ἐγρηγόρων>ἐγρήγορος ἐγρηγόρους>ἐγρήγορος ἐγρήγοροι>ἐγρήγορος ἐγρηγόροις>ἐγρήγορος
ταρτάρου>τάρταρος θυμῶν>θυμός δύσεις>δύσις δρόμους>δρόμος κοῖλοι>κοῖλος κηροῦ>κηρός κατόπτην>κατόπτης διορισμοῦ>διορισμός ὁμοίους>ὅμοιος
ἔτου>ἔτος ὅτʼ>ὅτε ὅτ᾽>ὅτε ἐτʼ>ἔτι ἔτʼ>ἔτι οὔτ᾽>οὔτε οὔτʼ>οὔτε δέονται>δέομαι εἲν>ιν εἵν>ιν εἴν>ιν εἰν>ιν εἲρ>ιρ εἲμ>ιμ Διατοῦτο>διά
διατοῦτο>διά ἐπαοιδὰς>ἐπαοιδή κατησθίοσαν>κατεσθίω εἴτι>εἰ καταβραχὺ>καταβραχύ δεκατριῶν>δεκατρεῖς δεκατρεῖς>δεκατρεῖς δεκαεπτά>δεκαεπτά δεκαοκτώ>δεκαοκτώ Καὶλἰδοὺ>καί δὀ>δέ λήψετε>λαμβάνω
ἀργυγᾶ>ἀργυροῦς υἱέμου>υἱός ξύλατοῦ>ξύλον μητπός>μήτηρ ἀρλυρίον>ἀργύριον πατοὸς>πατήρ ὄκῳ>οἶκος ἱεπεῖς>ἱερεύς ἐζῳκοδόμησεν>οἰκοδομέω
ὅτιδοὐχ>ὅτι ὅτς>ὅτι ὑτῶ>αὐτός τσὺς>ὁ τοῶ>ὁ τιῦ>ὁ τῶυ>ὁ σὕτως>οὕτως ἱνατί>ἱνατί καταμέρος>μέρος ἐκομίσαντομισθόν>κομίζω αὐτοῦνόμους>αὐτός
πάντωρ>παντοκράτωρ ἠγηοχέναι>ἄγω ἐμεήσαν>ἐλεέω πασανισθεὶς>βασανίζω παιδάμε>παιδάριον ἐπινομίσητε>νομίζω ἐπινομισητε>νομίζω
ὑποτομεῦσι>ὑποτομεύς τετελέσθω>τελέω συνεβράσθη>συνεκβράζω πυρωτῶν>πυρωτής παρησφαλίσατο>παρασφαλίζομαι περιβωμίων>περιβώμιον
ἐκκεκοσμημένον>ἐκκοσμέω συνεριζοντων>συνερίζω ἰχθυϊκῆς>ἰχθυϊκός ἐπαρκῶς>ἐπαρκῶς ἐπιμιξίας>ἐπιμιξία ἀναδέδειχεν>ἀναδείκνυμι
δυσημερήσας>δυσημερέω χεροκένως>κενός ἜΓΡΑΨΕΔΑΡΕΙΩ>γράφω Ἴσκα>Ἴσκα προσγαμετῆς>γαμετή ἁμμαζειβὶ>ἁμμαζειβί τρίος>τρεῖς πεντη>πεντήκοντα
κονταδύο>πεντήκοντα δεκακαιοκτὼ>δεκαοκτώ δεκαοκτὼ>δεκαοκτώ ἢστραψεν>ἀστράπτω ὑπερμαχοῦντα>ὑπερμαχέω μακαριότης>μακαριότης
διαγωνιῶντος>διαγωνιάω πολυδάκρυον>πολύδακρυς ἑλὼν>αἱρέω ἰδον>ὁράω ἰδὸν>ὁράω ἡμέεᾳ>ἡμέρα'''.split())
TIENTAL = {'εικοσι': 'εἴκοσι', 'τριακοντα': 'τριάκοντα', 'τεσσαρακοντα': 'τεσσαράκοντα', 'πεντηκοντα': 'πεντήκοντα',
           'εξηκοντα': 'ἑξήκοντα', 'εβδομηκοντα': 'ἑβδομήκοντα', 'ογδοηκοντα': 'ὀγδοήκοντα', 'εννενηκοντα': 'ἐνενήκοντα'}
TELWOORD = {'εισ', 'μιασ', 'μια', 'δυο', 'τρεισ', 'τρια', 'τριων', 'τεσσαρεσ', 'τεσσαρα', 'πεντε', 'εξ', 'επτα', 'οκτω', 'εννεα'}

nfc = lambda s: unicodedata.normalize('NFC', s)


def kaal(w):
    """zonder accenten, spiritus, leestekens en hoofdletters"""
    w = ''.join(c for c in unicodedata.normalize('NFD', w) if not unicodedata.combining(c))
    return re.sub(r'[^α-ωϲϛϟ]', '', w.lower().replace('ς', 'σ')).replace('ϲ', 'σ')


def vorm(w):
    """woordvorm met accent: gravis = acutus, het tweede (enclitische) accent weg, kleine letters"""
    w = unicodedata.normalize('NFD', w.lower()).replace('\u0300', '\u0301').replace('ς', 'σ').replace('ϲ', 'σ')
    w = re.sub(r'[^α-ω\u0301\u0342\u0345\u0308\u0313\u0314]', '', w)
    acc = [m.start() for m in re.finditer('[\u0301\u0342]', w)]
    return w[:acc[1]] + w[acc[1] + 1:] if len(acc) > 1 else w


VORM = {vorm(x): nfc(y) for x, y in VORM.items()}
HANDV = {vorm(x): nfc(y) for x, y in HAND.items()}


def variant(x):
    """spellingen gelijktrekken: λήμψομαι/λήψομαι, ἐξολεθρ-/ἐξολοθρ-, οὐθείς/οὐδείς, συνκ-/συγκ-, ττ/σσ, ει/ι, dubbele medeklinkers"""
    for a, b in (('λημψ', 'ληψ'), ('λημπτ', 'ληπτ'), ('ολεθρ', 'ολοθρ'), ('ουθε', 'ουδε'), ('μηθε', 'μηδε'), ('νκ', 'γκ'), ('νγ', 'γγ'),
                 ('νχ', 'γχ'), ('νμ', 'μμ'), ('νλ', 'λλ'), ('νσ', 'σσ'), ('νπ', 'μπ'), ('νβ', 'μβ'), ('νφ', 'μφ'), ('ττ', 'σσ'), ('ει', 'ι'),
                 ('γιγν', 'γιν'), ('εννενηκ', 'ενενηκ')):
        x = x.replace(a, b)
    x = re.sub(r'(.)\1', r'\1', x)
    return re.sub(r'(?<=[ει])ν$', '', x)


def lees(p):
    """[[c:v, [woorden], [lemma's] of None]] per regel (¶ en de titel overgeslagen)"""
    out = []
    for line in open(p, encoding='utf-8').read().splitlines()[1:]:
        q = line.split('\t')
        if len(q) > 1:
            out.append((q[0], q[1].split(), q[2].split() if len(q) > 2 else None))
    return out


def lijn(job):
    """twee woordreeksen naast elkaar leggen; een paar rondes, want sommige boeken hebben verplaatste stukken"""
    naam, A, B = job
    m, IA, IB = {}, list(range(len(A))), list(range(len(B)))
    for ronde in range(6):
        sm = difflib.SequenceMatcher(None, [A[i] for i in IA], [B[j] for j in IB], autojunk=True)
        ua, ub = set(), set()
        for x, y, n in sm.get_matching_blocks():
            if n < (1 if ronde == 0 else 4):
                continue
            for t in range(n):
                m[IA[x + t]] = IB[y + t]
                ua.add(x + t)
                ub.add(y + t)
        IA = [i for q, i in enumerate(IA) if q not in ua]
        IB = [i for q, i in enumerate(IB) if q not in ub]
        if len(ua) < 20 or not IA or not IB:
            break
    return naam, m


def rahlfs(d):
    rd = lambda p: [x.rstrip('\n').split('\t') for x in open(os.path.join(d, p), encoding='utf-8')]
    words, lex = rd('01_wordlist_unicode/text_accented.csv'), rd('02_lexemes/OSSP_lexemes.csv')
    starts = sorted((int(n), ref) for ref, n in rd('08_versification/001_verse_c_modified_KEEP.csv'))
    boek, j = collections.defaultdict(list), 0
    for i in range(len(words)):
        while j + 1 < len(starts) and starts[j + 1][0] <= i + 1:
            j += 1
        b, c, v = starts[j][1].split('.')[:3]
        w, lm = words[i][-1], nfc(lex[i][-1])
        if kaal(w).startswith('επεποθ'):
            lm = nfc('ἐπιποθέω')
        lm = TOKFIX.get((b, c, v, w), lm)
        if b == 'Prov' and c.isdigit() and 32 <= int(c) <= 36:      # de database telt Spr 25-29 als 32-36
            c = str(int(c) - 7)
        boek[b].append((f'{c}:{v}', w, lm))
    return boek


def main(src):
    br = {os.path.basename(f)[:-4]: lees(f) for f in sorted(glob.glob(os.path.join(GR, 'lxx', '*.txt')))}
    nt = {os.path.basename(f)[:-4]: lees(f) for f in sorted(glob.glob(os.path.join(GR, 'nt', '*.txt')))}
    ra = rahlfs(os.path.join(src, 'lxx'))
    # ---- één lemmanaam voor LXX en NT ----
    n_ra = collections.Counter(t[2] for ts in ra.values() for t in ts)
    n_nt = collections.Counter(nfc(x) for ls in nt.values() for _, _, lm in ls for x in lm)
    samen = {}
    for x in SAMEN.split():
        a, b = map(nfc, x.split('>'))
        if a != b:
            samen[a] = b
    naamsleutel = lambda x: re.sub('ει', 'ι', kaal(x))
    per = collections.defaultdict(list)
    for x in list(n_ra) + [y for y in n_nt if y not in n_ra]:
        if x not in samen:
            per[(x[:1].isupper(), naamsleutel(x) if x[:1].isupper() else kaal(x))].append(x)
    for (hoofd, _), xs in per.items():
        if len(xs) < 2:
            continue
        # namen: één spelling (de vorm met accent uit het NT heeft voorrang); gewone woorden: alleen samen als één ervan in geen
        # van beide teksten naast de andere voorkomt (πότε/ποτέ blijven dus twee woorden)
        if hoofd:
            doel = max(xs, key=lambda x: (x in n_nt, x != kaal(x) and any(unicodedata.combining(c) for c in unicodedata.normalize('NFD', x)), n_ra[x]))
            for x in xs:
                if x != doel:
                    samen[x] = doel
        else:
            alleen_nt = [x for x in xs if x not in n_ra]
            lxx = [x for x in xs if x in n_ra]
            if len(alleen_nt) == 1 and len(lxx) == 1 and lxx[0] not in n_nt:
                samen[lxx[0]] = alleen_nt[0]

    def norm(x):
        x = nfc(x)
        for _ in range(4):
            if x not in samen:
                break
            x = samen[x]
        return x
    ra = {b: [(r, w, VORM.get(vorm(w)) or norm(l)) for r, w, l in ts] for b, ts in ra.items()}
    # ---- woordvorm -> lemma ----
    F1, F2, F3 = (collections.defaultdict(collections.Counter) for _ in range(3))

    def leer(w, lm, n=1):
        F1[vorm(w)][lm] += n
        F2[kaal(w)][lm] += n
        F3[variant(kaal(w))][lm] += n
    for ts in ra.values():
        for _, w, lm in ts:
            leer(w, lm)
    for ls in nt.values():
        for _, ws, lm in ls:
            for w, x in zip(ws, lm):
                leer(w, norm(x))
    bekend = {x for c in F1.values() for x in c}
    lsj = {}
    for line in open(os.path.join(src, 'lsj', 'shortdefsGreekEnglishLogeion'), encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        if len(p) > 1:
            lsj.setdefault(nfc(p[0]), p[1].strip())
    lit = open(os.path.join(src, 'cltk', 'lemmata', 'greek_lemmata_cltk.py'), encoding='utf-8').read()
    C1, C2 = {}, collections.defaultdict(set)
    for w, x in ast.literal_eval(lit[lit.index('{'):lit.rindex('}') + 1]).items():
        x = norm(re.sub(r'\d+$', '', x))
        if x in bekend or x in lsj:
            C1[vorm(w)] = x
            C2[kaal(w)].add(x)
    B2 = {}
    for x in sorted(bekend, key=lambda x: n_ra[x] + n_nt[x]):
        B2[kaal(x)] = x
    # ---- naast elkaar leggen ----
    vlak = {s: [w for _, ws, _ in ls for w in ws] for s, ls in br.items()}
    jobs = sorted(((b, [kaal(w) for w in vlak[s]], [kaal(t[1]) for t in ra[b]]) for b, s in RAHLFS.items()), key=lambda j: -len(j[1]))
    with ProcessPoolExecutor() as ex:
        M = dict(ex.map(lijn, jobs))
    eerste = {}                                                   # eerste woord van elk vers
    for s, ls in br.items():
        n, eerste[s] = 0, set()
        for _, ws, _ in ls:
            eerste[s].add(n)
            n += len(ws)
    stat, res, geen = collections.defaultdict(collections.Counter), {}, collections.Counter()
    hoofd = {s: b for b, s in reversed(list(RAHLFS.items()))}

    naamwoord = {kaal(x): x for x in bekend if re.search('[οό]ς$', x)}

    def klassiek(x, k_):
        """CLTK zet vormen als δρόμους en ὁμοίους soms bij een werkwoord op -όω; staat het naamwoord in de Bijbel, dan dat"""
        m = re.match('(.+?)(ουσ|οισ|οι|ου|ων|ον|ω)$', k_)
        if m and kaal(x) == m.group(1) + 'οω' and m.group(1) + 'οσ' in naamwoord:
            return naamwoord[m.group(1) + 'οσ']
        return x

    def zoek(w, buur, begin):
        """(lemma, stap) voor een woord zonder gelijke in Rahlfs; buur = woorden van Rahlfs op dezelfde plaats; begin = begin van
        een zin (een hoofdletter midden in een zin is een naam: die krijgt geen lemma uit de klassieke lijst)"""
        f, k_ = vorm(w), kaal(w)
        if f in VORM or f in HANDV:
            return VORM.get(f) or HANDV[f], '2 woordvorm'
        for tab, key in ((F1, f), (F2, k_)) + (((F2, k_ + 'ν'),) if k_[-1] in 'ει' else ()):
            if key in tab:
                c = tab[key]
                hier = [x for _, x in buur if x in c]
                return (hier[0] if hier else c.most_common(1)[0][0]), '2 woordvorm'
        for t, x in TIENTAL.items():
            if k_.startswith(t) and k_[len(t):] in TELWOORD:
                return nfc(x), '2 woordvorm'
        kern = re.sub(r'^\W+', '', w)
        mag = begin or not kern[:1].isupper()
        n = 'ν' if k_[-1] in 'ει' else ''
        c1 = mag and (C1.get(f) or (n and C1.get(vorm(re.sub(r'\W+$', '', w)) + n)))
        if c1 and (c1 in bekend or kaal(c1) in B2):
            return klassiek(B2.get(kaal(c1), c1) if c1 not in bekend else c1, k_), '5 klassiek'
        best = max(((difflib.SequenceMatcher(None, k_, kaal(bw)).ratio(), x) for bw, x in buur), default=(0, None))
        if best[0] >= .75 and len(k_) > 3:
            return best[1], '3 zelfde plaats'
        if c1:
            return klassiek(c1, k_), '5 klassiek'
        if variant(k_) in F3 and len(k_) > 2:
            return F3[variant(k_)].most_common(1)[0][0], '4 spelling'
        if mag and len(C2.get(k_, ())) == 1:
            return klassiek(next(iter(C2[k_])), k_), '5 klassiek'
        los = re.sub(r'[\[\]{}()]', '', w)
        los = unicodedata.normalize('NFD', re.sub(r'^\W+|\W+$', '', los)).replace('\u0300', '\u0301')
        return '=' + nfc(los), '6 geen'
    for s, ws in vlak.items():
        b = hoofd.get(s)
        m, R = (M[b], ra[b]) if b else ({}, [])
        out = []
        terug = {j: i for i, j in m.items()}
        ank = -1                                                  # laatste plaats in Rahlfs
        for i, w in enumerate(ws):
            if not kaal(w):
                out.append('-')
                continue
            if i in m:
                ank = m[i]
                out.append(R[ank][2])
                stat[s]['1 gelijk'] += 1
                continue
            buur = []
            if b:
                for j in range(max(0, ank - 2), min(len(R), ank + 9)):
                    if j not in terug:
                        buur.append((R[j][1], R[j][2]))
            x, stap = zoek(w, buur, i == 0 or bool(re.search(r'[.·;:]\W*$', ws[i - 1])) or i in eerste[s])
            stat[s][stap] += 1
            if stap[0] == '6':
                geen[x] += 1
            out.append(x)
        res[s] = out
    # ---- wat alleen in Rahlfs staat ----
    extra = collections.defaultdict(list)
    for b, ts in ra.items():
        s = RAHLFS.get(b)
        terug = {j: i for i, j in M[b].items()} if s else {}
        ank = 0
        for j, (ref, w, lm) in enumerate(ts):
            if j in terug:
                ank = terug[j]
                continue
            if s and lm in res[s][max(0, ank - 8):ank + 12]:         # zelfde woord, andere vorm of volgorde
                continue
            r = f'{b} {ref}'
            if r not in extra[lm]:
                extra[lm].append(r)
    # ---- schrijven ----
    os.makedirs(UIT, exist_ok=True)
    gebruikt = set(extra)
    for s, ls in list(br.items()) + list(nt.items()):
        rij, i = [], 0
        for ref, ws, lm in ls:
            x = [norm(y).replace(' ', '_') for y in lm] if lm else [y.replace(' ', '_') for y in res[s][i:i + len(ws)]]
            assert len(x) == len(ws), (s, ref)
            i += len(ws)
            gebruikt.update(x)
            rij.append(ref + '\t' + ' '.join(x))
        open(os.path.join(UIT, s + '.txt'), 'w', encoding='utf-8').write('\n'.join(rij) + '\n')
    with open(os.path.join(UIT, '_rahlfs.tsv'), 'w', encoding='utf-8') as f:
        for lm in sorted(extra, key=lambda x: (kaal(x), x)):
            f.write(lm.replace(' ', '_') + '\t' + ' '.join(r.replace(' ', '_') for r in extra[lm]) + '\n')
    dod = {}
    for i, line in enumerate(open(os.path.join(src, 'dodson', 'dodson.xml'), encoding='utf-8').read().split('<entry')[1:]):
        n = re.search(r'n="([^",]+)', line)
        g = re.search(r'<def role="brief">(.*?)</def>', line, re.S)
        if n and g:
            naam = nfc(n.group(1).split('|')[0].split(',')[0].strip())
            dod.setdefault(naam, re.sub(r'\s+', ' ', g.group(1)).strip())
    andere = collections.defaultdict(list)
    for x in samen:
        if norm(x) != x and x in n_ra | n_nt and not re.search(r'ʹ$', x):
            andere[norm(x)].append(x)
    with open(os.path.join(UIT, '_woorden.tsv'), 'w', encoding='utf-8') as f:
        for lm in sorted(gebruikt - {'-'}, key=lambda x: (kaal(x), x)):
            al = andere.get(lm, [])
            d, bron = next(((t[y], z) for t, z in ((dod, 'D'), (lsj, 'L')) for y in [lm] + al if y in t), ('', ''))
            if d or al:
                f.write(f'{lm}\t{d}\t{bron}\t{" ".join(al)}\n')
    tot = sum(stat.values(), collections.Counter())
    print('totaal', dict(sorted(tot.items())))
    for s in ('4-makkabeeen', '3-makkabeeen', 'enoch', 'gebed-van-manasse', 'psalmen'):
        print(s, dict(sorted(stat[s].items())))
    print('lemma\'s', len(gebruikt), 'alleen in Rahlfs:', sum(map(len, extra.values())), 'plaatsen')
    print('zonder lemma', len(geen), sum(geen.values()), ' '.join(f'{x}:{n}' for x, n in geen.most_common(400)))


if __name__ == '__main__':
    main(sys.argv[1])
