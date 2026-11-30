<p align="center">
  <img src="docs/banner.png" alt="CleanYourMail — la tua casella di posta, senza il rumore" width="100%">
</p>

<p align="center">
  <a href="https://github.com/jparedesDS/cleanyourmail-app/actions/workflows/tests.yml"><img src="https://github.com/jparedesDS/cleanyourmail-app/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
  <img src="https://img.shields.io/badge/license-MIT-b9f36a?labelColor=08110d" alt="MIT">
  <img src="https://img.shields.io/badge/python-3.12%2B-b9f36a?labelColor=08110d" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/windows-10%2F11%20x64-b9f36a?labelColor=08110d" alt="Windows 10/11 x64">
  <img src="https://img.shields.io/badge/local--by--default-opt%20in%20feedback-b9f36a?labelColor=08110d" alt="Locale per impostazione predefinita; feedback facoltativo">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.pt-BR.md">Português (BR)</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <b>Italiano</b> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.zh-TW.md">繁體中文</a> ·
  <a href="README.ko.md">한국어</a>
</p>

# App CleanYourMail

**La tua casella di posta, senza il rumore — come app nativa per Windows.** L'app CleanYourMail è un
front end PySide6 per la CLI [CleanYourMail](https://github.com/jparedesDS/cleanyourmail). Ti guida
nella connessione di una casella, nella scelta di cosa pulire, nella revisione di un piano reversibile
e nell'annullamento.

Niente browser, niente server locale, niente account, niente telemetria, nessun accesso al corpo dei
messaggi, nessuna eliminazione definitiva. L'app contatta da sola solo il feed pubblico delle release
GitHub (per gli aggiornamenti) e il Worker di feedback (solo dopo **Invia** e il consenso).

> **Stato:** `0.7.0` è l'attuale release Early MVP per Windows. Include la CLI CleanYourMail `2.0.1`
> congelata come sidecar e analizza l'intera casella di posta, senza il limite di 365 giorni, in
> lotti dei 5 mittenti più grandi. Gli aggiornamenti automatici restano: l'app installata controlla
> la release pubblica GitHub, verifica lo SHA-256 dell'installer e installa dopo una conferma. Gmail
> funziona; Outlook.com e Hotmail funzionano tramite Microsoft Graph; Microsoft 365 è condizionato.
> Vedi [Stato dei provider](#provider-status).

## Download

[CleanYourMail app 0.7.0 per Windows 10/11 x64](https://github.com/jparedesDS/cleanyourmail-app/releases/latest)
è un installer per utente che include la CLI CleanYourMail `2.0.1` fissata come sidecar e non
richiede privilegi di amministratore.

L'installer 0.7.0 non è firmato. Al primo avvio Windows SmartScreen potrebbe mostrare un avviso di
editore sconosciuto: scegli **Ulteriori informazioni**, poi **Esegui comunque**, e confronta lo
SHA-256 pubblicato con la release con `CleanYourMail-Setup-0.7.0.exe`:

```powershell
Get-FileHash .\CleanYourMail-Setup-0.7.0.exe -Algorithm SHA256
```

La release pubblica anche un file `.sha256` nel formato `HASH  filename`.

## Aggiornamenti automatici

L'app installata controlla la [release pubblica su GitHub](https://github.com/jparedesDS/cleanyourmail-app/releases/latest)
al massimo ogni sei ore, e il pulsante **Updates** nell'intestazione controlla su richiesta. La
richiesta comunica a GitHub la versione dell'app e il tuo IP; non invia dati dell'account, della
casella o token.

Quando esiste una versione più recente, un banner propone **Install update** e **Later**.
**Install update** chiede una conferma. Poi l'app scarica l'esatto `CleanYourMail-Setup-<version>.exe`
e il relativo `.sha256` via HTTPS, verifica lo SHA-256 prima di eseguire qualsiasi cosa, si chiude,
esegue l'installer in silenzio per l'utente corrente e riapre la nuova versione.

Un aggiornamento fallito non entra mai in loop e non si installa mai mentre l'app è ancora in esecuzione.
Un controllo automatico fallito resta silenzioso;
premi **Updates** per riprovare manualmente. Un controllo manuale fallito mostra un messaggio
localizzato con **Open GitHub**. Se alla release manca un installer o un checksum valido, il banner
propone **Open GitHub** invece di **Install update**. Se il download, la verifica o l'hash
falliscono, compare un errore localizzato con **Install update** per riprovare e **Open GitHub** per
la pagina della release. Se l'helper di aggiornamento non può partire, l'app resta aperta e il
banner propone **Open GitHub**. Se l'installer parte ma fallisce, l'helper riapre la vecchia app;
non resta un banner di errore salvato, quindi usa **Updates** per riprovare o apri la pagina della
release manualmente.

L'installer 0.7.0 non è firmato, quindi SmartScreen può avvisare durante l'aggiornamento come quando
lo esegui a mano: scegli **Ulteriori informazioni**, poi **Esegui comunque**. Lo SHA-256 dimostra che
il download è integro, non chi lo ha pubblicato; la firma del codice è il prossimo passo di sicurezza.
Se l'installazione automatica non è disponibile (ad esempio eseguendo dal codice sorgente), lo stesso
flusso propone la pagina della release per installare manualmente.

Gmail funziona con una password per le app e la verifica in due passaggi. Outlook.com e Hotmail
funzionano con l'accesso Microsoft (Microsoft Graph). Gli account di lavoro o scuola Microsoft 365
possono funzionare se la tua organizzazione lo consente. In caso contrario, l'app mostra un
messaggio che puoi inoltrare al tuo amministratore IT. macOS e Linux sono fuori ambito per la 0.7.0.

## Perché questa app

La CLI CleanYourMail è il motore e la fonte di verità. Gestisce già l'accesso IMAP, la
classificazione, i piani, gli spostamenti reversibili e il journal di annullamento. Quello che non
offre è un percorso breve per chi non vuole usare un terminale o modificare un file TOML.

Questa app aggiunge quel percorso senza duplicare il motore:

- Scegli un provider e connettiti senza scrivere una configurazione a mano.
- Scegli categorie e modalità con caselle di controllo e pulsanti di opzione.
- Esegui la scansione, leggi il report e controlla il piano prima che qualcosa cambi.
- Applica solo dopo una revisione esplicita, poi annulla dalla stessa finestra.
- Leggi ogni schermata in inglese o spagnolo.

L'app non implementa mai IMAP, pianificazione, spostamenti, annullamento o disiscrizione. Chiama il
sidecar congelato della CLI CleanYourMail e mostra il risultato, così esiste un solo modello di
sicurezza e un solo insieme di regole.

## Screenshot

<p align="center">
  <img src="docs/images/app-provider.png" alt="Scegli un provider e inserisci l'indirizzo della casella" width="49%">
  <img src="docs/images/app-review.png" alt="Rivedi il piano prima di applicarlo" width="49%">
</p>

<p align="center"><em>Dati demo sintetici. Scegli un provider e controlla il piano prima di applicare qualsiasi cosa.</em></p>

## Requisiti

- Windows 10/11 x64 per l'installer.
- Python **3.12+** solo per l'esecuzione dal codice sorgente.
- Il sidecar della CLI CleanYourMail `2.0.1`. L'installer lo include; per lo sviluppo, imposta
  `CYM_CLI` su un `cym-cli.exe` compilato con lo stesso contratto JSON. L'app non esegue `mail.py`
  direttamente.

## Sviluppo

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
python -m cleanyourmail_app --version
```

`python -m cleanyourmail_app --version` stampa `CleanYourMail app 0.7.0`.

Esegui i test:

```bash
python -m pytest -q
```

La suite usa fixture CLI simulate. Non richiede mai una casella reale, credenziali o accesso alla rete.

## Cosa fa l'app

1. **Benvenuto / provider.** Gmail, Outlook / Microsoft 365, Yahoo, iCloud, Fastmail, Proton Bridge
   o IMAP personalizzato, più l'indirizzo email.
2. **Connessione.** Per Gmail un flusso guidato con password per le app, per Outlook.com, Hotmail e
   Microsoft 365 l'accesso Microsoft (Graph), per gli altri un aiuto specifico del provider per la
   password per le app. La password normale non viene mai richiesta.
3. **Preferenze.** Categorie da pulire, cartelle o archivio, protezioni, limiti e lingua. I limiti
   predefiniti seguono la CLI 2.0: 500 spostamenti e 200 per gruppo. I nomi delle cartelle seguono
   la lingua dell'app.
4. **Revisione e pulizia, a lotti.** Ogni lotto comprende i 5 mittenti più grandi. Una tabella per
   mittente mostra cosa viene spostato, cosa resta e perché. Dopo una conferma viene applicato
   l'intero lotto. La scansione copre l'intera casella.
5. **Controllo.** Guarda le tue cartelle, poi continua oppure annulla quel lotto. **Continua con il
   lotto successivo** ripete i passaggi 4 e 5 finché non resta più nulla.
6. **Disiscrizione.** Proposta dopo ogni lotto verificato. Prima c'è una prova a secco, che avvisa
   che una disiscrizione non si può annullare. L'invio è facoltativo e viene confermato prima; **No,
   grazie** lo salta. I link manuali sono mostrati solo come testo. Su Outlook (Graph) la
   disiscrizione via email è disattivata.
7. **Fine.** Regole per la nuova posta: un'esportazione XML di Gmail o un file Sieve (Fastmail,
   Proton, personalizzato); per Outlook, Yahoo e iCloud ci sono passaggi manuali. La chiusura mostra
   una riga di annullamento per lotto e ti ricorda di rimuovere la password per le app o l'accesso
   Microsoft.

Quando riavvii l'app, riprende dal passaggio giusto grazie a `status --json` della CLI. Gli errori
della CLI compaiono come messaggi chiari in inglese o spagnolo. Su Microsoft 365, un blocco del
consenso mostra un messaggio da inoltrare all'IT, con l'ID dell'app.

## Feedback

Il feedback è **facoltativo e manuale**. Aprilo con il pulsante **Feedback** nell'intestazione
dell'app oppure usa il [modulo sul sito](https://cleanyourmail.org/#feedback). Nessun dato di feedback
viene raccolto in background e il modulo non invia niente finché non premi **Invia** e accetti la riga
di consenso. L'unica richiesta di rete automatica è il controllo degli aggiornamenti descritto sopra.

- L'app precompila una **checklist modificabile** con le versioni dell'app e del sidecar, la versione
  di Windows, il nome del provider, la modalità cartelle/archivio, le categorie selezionate e la
  lingua.
- Modifica o elimina tutto ciò che non vuoi condividere. **Non** inserire password, token, indirizzi
  email, oggetti delle email, ID dei messaggi o percorsi di file nel messaggio o nella checklist.
- Il campo di contatto facoltativo è l'unico posto in cui lasciare un handle Discord, un nome utente
  GitHub o un indirizzo email. Non è mai obbligatorio.
- La richiesta va a un Cloudflare Worker (`cleanyourmail-feedback`), che la valida e la inoltra a un
  canale Discord privato. Il webhook di Discord è un segreto Cloudflare e non viene mai distribuito
  con l'app o il sito.
- Non ci sono **account, telemetria, analisi o segnalazione di crash**. Il Worker non memorizza il
  corpo dei messaggi e applica un rate limit breve basato su hash IP con salt.

<a id="provider-status"></a>

## Stato dei provider

| Provider | Percorso nell'app | Stato |
|---|---|---|
| Gmail | Password per le app + 2FA | superato, validato con CLI 2.0.1 |
| Outlook.com / Hotmail | Accesso Microsoft (Graph) | funziona; la disiscrizione via email è disattivata |
| Microsoft 365 | Accesso Microsoft (Graph) | condizionato: può funzionare se la tua organizzazione lo consente; non validato dal vivo |
| Yahoo, iCloud | Password per le app | documentato, non validato dal vivo |
| Fastmail | Password per le app | documentato, non testato con smoke test |
| Proton Bridge | Password Bridge | documentato, non testato con smoke test |
| IMAP personalizzato | Host; porta fissa 993 con TLS | documentato, non testato con smoke test |

L'app riporta questi stati con onestà. Non afferma che Microsoft 365, Yahoo o iCloud siano validati.

## Modello di sicurezza

- **Locale per impostazione predefinita, tranne il feedback facoltativo.** Nessun account, cloud,
  telemetria o accesso ai corpi dei messaggi. L'app effettua due richieste proprie: il controllo
  pubblico delle release GitHub (solo versione e IP; al massimo ogni sei ore o con **Updates**) e il
  POST di feedback dopo Invia e consenso. L'accesso di rete alla posta appartiene al sidecar.
- **Aggiornamenti verificati.** L'installer viene scaricato via HTTPS dalla release GitHub, verificato
  con lo SHA-256 pubblicato ed eseguito solo dopo una conferma. L'installer 0.7.0 non è firmato,
  quindi SmartScreen può avvisare; lo SHA-256 dimostra l'integrità, non l'autore.
- **Solo CLI.** L'app non può aggiungere capacità che la CLI non ha.
- **Nessun segreto in argv.** Le password per le app vengono scritte nel `password_file` della CLI;
  l'app non le passa mai come argomenti della riga di comando.
- **Nessun segreto a riposo nelle impostazioni dell'app.** I segreti non entrano mai in QSettings,
  nei log, nei dialoghi di errore o nell'output dei test.
- **Prima la revisione.** Nessuna scrittura senza un piano rivisto; l'annullamento resta a un clic.
- **Nessuna eliminazione definitiva.** Spostamenti e archiviazioni sono reversibili.
- **La disiscrizione è facoltativa e confermata.** Dopo un lotto verificato, l'app fa prima una
  prova a secco e avvisa che non si può annullare. Non viene inviato nulla senza la tua conferma, e
  **No, grazie** la salta.
- **Inglese e spagnolo di pari livello.** Ogni stringa vive in `i18n/*.json`.

Vedi [SECURITY.md](SECURITY.md) per come segnalare una vulnerabilità.

## Struttura del progetto

| Percorso | Cos'è |
|---|---|
| `src/cleanyourmail_app/` | Pacchetto dell'app nativa. |
| `src/cleanyourmail_app/version.py` | Unica fonte della versione dell'app. |
| `src/cleanyourmail_app/__main__.py` | Punto di ingresso per `python -m cleanyourmail_app`. |
| `src/cleanyourmail_app/app.py` | Costruisce i servizi locali e apre la procedura guidata. |
| `src/cleanyourmail_app/ui/` | Finestra, pagine, widget, tema e risorse PySide6. |
| `src/cleanyourmail_app/domain/` | Catalogo provider, impostazioni, preferenze e modelli di piano. |
| `src/cleanyourmail_app/services/` | Client sidecar (`cli.py`), configurazione (`config.py`), segreti (`secrets.py`), OAuth (`oauth.py`) e impostazioni (`settings.py`). |
| `src/cleanyourmail_app/i18n/` | Stringhe in inglese e spagnolo. |
| `scripts/` | Build di sidecar e app e smoke test dell'installer. |
| `packaging/` | Script Inno Setup e icone. |
| `tests/` | Suite pytest e pytest-qt con fixture CLI simulate. |
| `docs/superpowers/specs/` | Documenti di design (app 0.3.0, feedback 0.4.0). |
| `docs/superpowers/plans/` | Piano di implementazione attività per attività. |

## Link

- Release dell'app: <https://github.com/jparedesDS/cleanyourmail-app/releases/latest>
- Skill e CLI: <https://github.com/jparedesDS/cleanyourmail>
- Sito web: <https://cleanyourmail.org/>
- Modello di sicurezza: <https://github.com/jparedesDS/cleanyourmail/blob/master/docs/SAFETY.md>

## ❤️ Supporto

Se questo progetto ti è utile, puoi sostenere il mio lavoro su Ko-fi o Buy Me a Coffee ☕

<a href="https://ko-fi.com/jparedesds" target="_blank"><img src="https://storage.ko-fi.com/cdn/kofi2.png?v=6" alt="Support me on Ko-fi" width="222"/></a> <a href="https://buymeacoffee.com/jparedesds" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="200"/></a>

## Licenza

MIT. Vedi [LICENSE](LICENSE).

---

<div align="center">
  <sub>Built and maintained by <a href="https://jparedesds.com/">jparedesDS.com</a> · <a href="https://huggingface.co/jparedesDS">Hugging Face</a> · <a href="https://github.com/jparedesDS">GitHub</a></sub>
</div>
