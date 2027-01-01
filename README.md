# Strompreis-Anzeige

Zeigt den aktuellen Strompreis (EPEX AT, Viertelstunden) inkl. Aufschlag und Netzkosten.
Preisdaten: Bundesnetzagentur | SMARD.de (direkt im Browser geladen), CC BY 4.0. Wetter für den Lüften-Hinweis: Open-Meteo.com, CC BY 4.0. Fehlt morgen bei SMARD ab Mittag noch, kommen die Stundenpreise von aWATTar (api.awattar.at) als Reserve.
Die frühere Reserve (Preisabruf per GitHub Action und Cloudflare-Worker) liegt im Git-Tag `mit-preis-reserve`. 
