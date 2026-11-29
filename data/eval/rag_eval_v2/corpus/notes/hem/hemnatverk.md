# Hemnätverket

Påhittat dokument, skrivet för OakGPT:s utvärderingsset rag_eval_v2. Alla adresser, namn och inställningar är uppdiktade.

## Routern

Routern är en Asterion AX3000 och står i hallen. Administrationssidan nås på
192.168.50.1. Det vanliga nätverket heter Ekbacken-5G och gästnätverket heter
Ekbacken-Gast. Gästnätverket stängs av automatiskt klockan 23.00.

## Adresser

DHCP delar ut adresser mellan 192.168.50.100 och 192.168.50.199. Följande enheter har
fasta adresser:

| Enhet | Adress |
| --- | --- |
| NAS (lagringsserver) | 192.168.50.20 |
| Skrivaren i arbetsrummet | 192.168.50.30 |
| Speldatorn | 192.168.50.40 |

## Säkerhetskopior

Datorerna säkerhetskopieras varje natt klockan 02.30 till NAS:en. NAS:en behåller
säkerhetskopiorna i 60 dagar och kopierar dem en gång i veckan, på söndagar, till en
extern disk.

## Underhåll

Routerns programvara uppdateras den första lördagen i varje månad.
