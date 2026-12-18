# Limite administrative

Fișierul uat.zip conține date geo-spatial.org pe baza ANCPI și INS, versiunea 26 martie 2025, prin [National Youth Foundation](https://github.com/National-Youth-Foundation/harta-romania-uat/tree/e009c1a99d897d3c84bf777e4bfb79403e611040).
Datele geografice adaptate se distribuie sub [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), separat de licența codului.

Am reconstituit inelele poligoanelor din arce TopoJSON, am normalizat majusculele numelor și am grupat poligoanele pe județe cu limite de încadrare și coordonate diferențiale. Bucureștiul este tratat ca o singură unitate. Limitele sunt orientative.

Pentru regenerare, descarcă [sursa TopoJSON](https://raw.githubusercontent.com/National-Youth-Foundation/harta-romania-uat/e009c1a99d897d3c84bf777e4bfb79403e611040/data/lau/ro_admin_lau_bucharest_merged_polygon.topojson) și rulează din rădăcina proiectului:

    python3 scripts/build_uat.py ro_admin_lau_bucharest_merged_polygon.topojson
    python3 scripts/test_uat.py
    node scripts/test_locality_cards.cjs
