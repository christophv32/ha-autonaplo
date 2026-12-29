"""Állandók."""
DOMAIN = "autonaplo"
VERZIO = "0.6.2"
CONF_NEV = "nev"
CONF_RENDSZAM = "rendszam"
CONF_KOVETO = "koveto"
CONF_ERTESITES = "ertesites"
CONF_WAZE_REGIO = "waze_regio"
CONF_PONTOK_NAP = "pontok_nap"
TIPUSOK = ("hatch", "szedan", "kombi", "suv", "pickup", "furgon")
KATEGORIAK = ("szerviz", "biztositas", "parkolas", "egyeb")
CONF_OCR = "ocr_cim"
CONF_AR = "ar_szenzor"
CONF_TOLTO = "tolto_szenzor"
CONF_KM = "km_szenzor"
CONF_MOBIL = "ertesites_szenzor"
HAJTASOK = ("uzemanyag", "elektromos", "hibrid")
ERTESITESEK = ("havi", "keves", "fogy")
# saját (helyi) és a GitHub-tárolóból telepített kiegészítő
OCR_CIMEK = ("http://local-autonaplo-ocr:8099", "http://d11284a9-autonaplo-ocr:8099")
IRATOK = ("biztositas", "forgalmi", "torzskonyv", "jogsi", "garancia", "egyeb")
ADATLAP = ("olaj", "olajl", "nyomas_elol", "nyomas_hatul", "tompitott", "tavolsagi", "akku", "lapat", "nyomatek", "huto", "alvaz", "megj")
UTCEL = ("ceges", "magan")
SZEZON = {
    "tel": (("gumi", "Téli gumi fent, legalább 4 mm"), ("akku", "Akkumulátor megmérve"), ("fagyallo", "Hűtőfolyadék fagyáspontja"), ("moso", "Téli szélvédőmosó"),
            ("lapat", "Ablaktörlő lapátok"), ("lampa", "Lámpák, ködlámpa"), ("kaparo", "Jégkaparó, kefe, kesztyű"), ("ajto", "Ajtógumik ápolása")),
    "nyar": (("gumi", "Nyári gumi fent, 3 mm fölött"), ("nyomas", "Guminyomás, pótkerék is"), ("klima", "Klímatisztítás, pollenszűrő"), ("huto", "Hűtőfolyadék szintje"),
             ("moso", "Nyári szélvédőmosó"), ("lapat", "Ablaktörlő lapátok"), ("fek", "Fék és futómű átnézve"), ("alvaz", "Alváz lemosása a só után"))}
KEREKEK = ("be", "je", "bh", "jh")
JEL = "autonaplo_valtozas_{}"
