<p align="center">
  <img src="docs/banner.png" alt="CleanYourMail — sua caixa de entrada, sem o ruído" width="100%">
</p>

<p align="center">
  <a href="https://github.com/jparedesDS/cleanyourmail-app/actions/workflows/tests.yml"><img src="https://github.com/jparedesDS/cleanyourmail-app/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
  <img src="https://img.shields.io/badge/license-MIT-b9f36a?labelColor=08110d" alt="MIT">
  <img src="https://img.shields.io/badge/python-3.12%2B-b9f36a?labelColor=08110d" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/windows-10%2F11%20x64-b9f36a?labelColor=08110d" alt="Windows 10/11 x64">
  <img src="https://img.shields.io/badge/local--by--default-opt%20in%20feedback-b9f36a?labelColor=08110d" alt="Local por padrão; feedback opcional">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.es.md">Español</a> ·
  <b>Português (BR)</b> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.it.md">Italiano</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.zh-TW.md">繁體中文</a> ·
  <a href="README.ko.md">한국어</a>
</p>

# CleanYourMail app

**Sua caixa de entrada, sem o ruído — como um app nativo para Windows.** O CleanYourMail app é uma
interface PySide6 para a CLI do [CleanYourMail](https://github.com/jparedesDS/cleanyourmail). Ele
guia você para conectar uma caixa de correio, escolher o que limpar, revisar um plano reversível e
desfazê-lo.

Sem navegador, sem servidor local, sem conta, sem telemetria, sem corpos de mensagem e sem exclusão
permanente. O app só contata o feed público de releases do GitHub (para atualizações) e o Worker de
feedback (somente após você pressionar Enviar e aceitar o consentimento).

> **Status:** `0.7.1` é a versão early-MVP atual para Windows. Ela inclui o sidecar congelado da CLI
> do CleanYourMail `2.0.1` e analisa toda a caixa de entrada, sem o limite de 365 dias, em lotes dos
> 5 maiores remetentes. As atualizações automáticas continuam: o app instalado consulta a release
> pública do GitHub, verifica o SHA-256 do instalador e instala após uma confirmação. O Gmail
> funciona; o Outlook.com e o Hotmail funcionam pelo Microsoft Graph; o Microsoft 365 é condicional.
> Veja o [status dos provedores](#provider-status).

## Download

[CleanYourMail app 0.7.1 para Windows 10/11 x64](https://github.com/jparedesDS/cleanyourmail-app/releases/latest)
é um instalador por usuário que inclui o sidecar fixado da CLI do CleanYourMail `2.0.1` e não exige
direitos de administrador.

O instalador 0.7.1 não tem assinatura de código. O Windows SmartScreen pode mostrar um aviso de
"Editor desconhecido" na primeira execução: escolha **Mais informações** e depois **Executar mesmo
assim**, e compare o SHA-256 publicado na release com o de `CleanYourMail-Setup-0.7.1.exe`:

```powershell
Get-FileHash .\CleanYourMail-Setup-0.7.1.exe -Algorithm SHA256
```

A release também publica um arquivo `.sha256` no formato `HASH  filename`.

## Atualizações automáticas

O app instalado consulta a [release pública do GitHub](https://github.com/jparedesDS/cleanyourmail-app/releases/latest)
no máximo a cada seis horas, e o botão **Updates** no cabeçalho consulta sob demanda. A requisição
identifica a versão do app e seu IP ao GitHub; ela não envia dados da conta, da caixa de correio nem
tokens.

Quando há uma versão mais nova, um banner oferece **Install update** e **Later**. **Install update**
pede uma confirmação. Depois o app baixa o `CleanYourMail-Setup-<version>.exe` exato e seu `.sha256`
por HTTPS, verifica o SHA-256 antes de executar qualquer coisa, fecha, executa o instalador em
silêncio para o usuário atual e reabre a nova versão.

Uma atualização falhada nunca entra em loop nem se instala enquanto o app ainda está em execução.
Se uma verificação automática falhar, nada é exibido;
pressione **Updates** para tentar manualmente. Se uma verificação manual falhar, aparece uma
mensagem localizada com **Open GitHub**. Se a release não tiver um instalador ou checksum válido, o
banner oferece **Open GitHub** em vez de **Install update**. Se o download, a verificação ou o hash
falhar, aparece um erro localizado com **Install update** para tentar de novo e **Open GitHub** para
a página da release. Se o assistente de atualização não puder iniciar, o app permanece aberto e o
banner oferece **Open GitHub**. Se o instalador iniciar mas falhar, o assistente reabre o app antigo;
não há um banner de erro salvo, então use **Updates** para tentar de novo ou abra a página da release
manualmente.

O instalador 0.7.1 não tem assinatura de código, então o SmartScreen pode avisar durante a
atualização como avisa ao executá-lo manualmente: escolha **Mais informações** e depois **Executar
mesmo assim**. O SHA-256 prova que o download está íntegro, não quem o publicou; a assinatura de
código é o próximo passo de segurança. Se a instalação automática não estiver disponível (por
exemplo, ao rodar a partir do código-fonte), o mesmo fluxo oferece a página da release para instalar
manualmente.

O Gmail funciona com uma senha de app e verificação em duas etapas. Outlook.com e Hotmail funcionam
com o login da Microsoft (Microsoft Graph). Contas de trabalho ou escola do Microsoft 365 podem
funcionar se a sua organização permitir. Se não permitir, o app mostra uma mensagem que você pode
encaminhar ao seu administrador de TI. macOS e Linux estão fora do escopo da 0.7.1.

## Por que este app

A CLI do CleanYourMail é o motor e a fonte da verdade. Ela já cuida do acesso IMAP, da classificação,
dos planos, dos movimentos reversíveis e do diário de desfazer. O que ela não oferece é um caminho
curto para quem não quer usar um terminal nem editar um arquivo TOML.

Este app adiciona esse caminho sem duplicar o motor:

- Escolha um provedor e conecte-se sem escrever uma configuração à mão.
- Escolha categorias e modo com caixas de seleção e botões de rádio.
- Escaneie, leia o relatório e inspecione o plano antes de qualquer mudança.
- Aplique só depois de uma revisão explícita e desfaça na mesma janela.
- Leia todas as telas em inglês ou espanhol.

O app nunca implementa IMAP, planejamento, movimentos, desfazer ou cancelamento de inscrição por
conta própria. Ele chama o sidecar congelado da CLI do CleanYourMail e renderiza o resultado, então
há um único modelo de segurança e um único conjunto de regras.

## Capturas de tela

<p align="center">
  <img src="docs/images/app-provider.png" alt="Escolha um provedor e informe o endereço da caixa de correio" width="49%">
  <img src="docs/images/app-review.png" alt="Revise o plano antes de aplicá-lo" width="49%">
</p>

<p align="center"><em>Dados de demonstração sintéticos. Escolha um provedor e revise o plano antes de aplicar qualquer coisa.</em></p>

## Requisitos

- Windows 10/11 x64 para o instalador.
- Python **3.12+** apenas para rodar a partir do código-fonte.
- O sidecar da CLI do CleanYourMail `2.0.1`. O instalador o inclui; para desenvolvimento, aponte
  `CYM_CLI` para um `cym-cli.exe` compilado com o mesmo contrato JSON. O app não executa `mail.py`
  diretamente.

## Desenvolvimento

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
python -m cleanyourmail_app --version
```

`python -m cleanyourmail_app --version` imprime `CleanYourMail app 0.7.1`.

Rode os testes:

```bash
python -m pytest -q
```

A suíte usa fixtures de CLI falsa. Ela nunca precisa de uma caixa de correio real, credenciais ou
acesso à rede.

## O que o app faz

1. **Boas-vindas / provedor.** Gmail, Outlook / Microsoft 365, Yahoo, iCloud, Fastmail, Proton
   Bridge ou IMAP personalizado, além do endereço de e-mail.
2. **Conexão.** Um fluxo guiado com senha de app para o Gmail, o login da Microsoft (Graph) para
   Outlook.com, Hotmail e Microsoft 365, e ajuda com a senha de app específica de cada provedor para
   os demais. A senha normal nunca é pedida.
3. **Preferências.** Categorias a limpar, pastas ou arquivo, proteções, limites e idioma. Os limites
   padrão seguem a CLI 2.0: 500 movimentos e 200 por grupo. Os nomes das pastas seguem o idioma do
   app.
4. **Revisar e limpar, em lotes.** Cada lote são os 5 maiores remetentes. Uma tabela por remetente
   mostra o que é movido, o que fica e por quê. Após uma confirmação, o lote inteiro é aplicado. A
   análise cobre toda a caixa de entrada.
5. **Verificar.** Olhe suas pastas e depois continue ou desfaça esse lote. **Continuar com o próximo
   lote** repete as etapas 4 e 5 até não sobrar nada.
6. **Cancelar inscrição.** Oferecido após cada lote verificado. Primeiro vem uma simulação, que
   avisa que cancelar uma inscrição não pode ser desfeito. O envio é opcional e confirmado antes;
   **Não, obrigado** pula essa etapa. Links manuais aparecem apenas como texto. No Outlook (Graph),
   o cancelamento por e-mail fica desativado.
7. **Concluir.** Regras para os novos e-mails: uma exportação XML do Gmail ou um arquivo Sieve
   (Fastmail, Proton, personalizado); Outlook, Yahoo e iCloud recebem etapas manuais. O encerramento
   mostra uma linha de desfazer por lote e lembra você de remover a senha de app ou o acesso da
   Microsoft.

Ao abrir o app de novo, ele retoma a etapa certa a partir de `status --json` da CLI. Os erros da CLI
aparecem como mensagens claras em inglês ou espanhol. No Microsoft 365, um bloqueio de consentimento
mostra uma mensagem para encaminhar à TI, com o ID do app.

## Feedback

O feedback é **opcional e manual**. Abra-o com o botão **Feedback** no cabeçalho do app ou use o
[formulário do site](https://cleanyourmail.org/#feedback). Nenhum dado de feedback é coletado em
segundo plano, e o formulário não envia nada até você apertar **Enviar** e aceitar a linha de
consentimento. A única requisição de rede automática é a verificação de atualizações descrita acima.

- O app preenche um **checklist editável** com as versões do app e do sidecar, a versão do Windows,
  o nome do provedor, o modo pasta/arquivamento, as categorias selecionadas e o idioma.
- Edite ou apague o que não quiser compartilhar. **Não** inclua senhas, tokens, endereços de e-mail,
  assuntos, IDs de mensagem ou caminhos de arquivo na mensagem nem no checklist.
- O campo de contato opcional é o único lugar para deixar um usuário do Discord, um nome de usuário
  do GitHub ou um endereço de e-mail. Ele nunca é obrigatório.
- A requisição vai para um Worker da Cloudflare (`cleanyourmail-feedback`), que a valida e a
  encaminha para um canal privado do Discord. O webhook do Discord é um segredo da Cloudflare e
  nunca é distribuído com o app nem com o site.
- **Não há conta, telemetria, analytics nem relatórios de falhas.** O Worker não armazena o corpo da
  mensagem e aplica um limite de frequência de curto prazo baseado no IP com sal.

<a id="provider-status"></a>

## Status dos provedores

| Provedor | Caminho no app | Status |
|---|---|---|
| Gmail | Senha de app + 2FA | aprovado, validado com a CLI 2.0.1 |
| Outlook.com / Hotmail | Login da Microsoft (Graph) | funciona; o cancelamento por e-mail fica desativado |
| Microsoft 365 | Login da Microsoft (Graph) | condicional: pode funcionar se a sua organização permitir; não validado ao vivo |
| Yahoo, iCloud | Senha de app | documentado, não validado ao vivo |
| Fastmail | Senha de app | documentado, sem smoke test |
| Proton Bridge | Senha do Bridge | documentado, sem smoke test |
| IMAP personalizado | Host; porta fixa 993 com TLS | documentado, sem smoke test |

O app relata esses estados com honestidade. Ele não afirma que Microsoft 365, Yahoo ou iCloud
estejam validados.

## Modelo de segurança

- **Local por padrão, exceto o feedback opcional.** Sem conta, nuvem, telemetria ou acesso ao corpo
  das mensagens. O app faz duas requisições próprias: a consulta pública de releases do GitHub (somente
  versão e IP; no máximo a cada seis horas ou ao pressionar **Updates**) e o POST de feedback após
  Enviar e consentir. O acesso de rede ao correio pertence ao sidecar.
- **Atualizações verificadas.** O instalador é baixado por HTTPS da release do GitHub, verificado com o
  SHA-256 publicado e executado somente após uma confirmação. O instalador 0.7.1 não tem assinatura de
  código, então o SmartScreen pode avisar; o SHA-256 prova integridade, não autoria.
- **Só a CLI.** O app não pode adicionar capacidades que a CLI não tem.
- **Nenhum segredo em argv.** As senhas de app são gravadas no `password_file` da CLI; o app nunca
  as passa como argumentos de linha de comando.
- **Nenhum segredo em repouso nas configurações do app.** Segredos nunca entram no QSettings, nos
  logs, nas caixas de erro nem na saída dos testes.
- **Revisar primeiro.** Nenhuma escrita sem um plano revisado; desfazer fica a um clique.
- **Sem exclusão permanente.** Movimentos e arquivamentos são reversíveis.
- **O cancelamento de inscrição é opcional e confirmado.** Após um lote verificado, o app faz
  primeiro uma simulação e avisa que isso não pode ser desfeito. Nada é enviado sem a sua
  confirmação, e **Não, obrigado** pula a etapa.
- **Inglês e espanhol de primeira classe.** Cada string fica em `i18n/*.json`.

Veja [SECURITY.md](SECURITY.md) para saber como relatar uma vulnerabilidade.

## Estrutura do projeto

| Caminho | O que é |
|---|---|
| `src/cleanyourmail_app/` | Pacote do app nativo. |
| `src/cleanyourmail_app/version.py` | Fonte única da versão do app. |
| `src/cleanyourmail_app/__main__.py` | Ponto de entrada de `python -m cleanyourmail_app`. |
| `src/cleanyourmail_app/app.py` | Monta os serviços locais e abre o assistente. |
| `src/cleanyourmail_app/ui/` | Janela, páginas, widgets, tema e recursos em PySide6. |
| `src/cleanyourmail_app/domain/` | Catálogo de provedores, configurações, preferências e modelos de plano. |
| `src/cleanyourmail_app/services/` | Cliente do sidecar (`cli.py`), configuração (`config.py`), segredos (`secrets.py`), OAuth (`oauth.py`) e configurações (`settings.py`). |
| `src/cleanyourmail_app/i18n/` | Strings em inglês e espanhol. |
| `scripts/` | Builds do sidecar e do app, e o smoke test do instalador. |
| `packaging/` | Script do Inno Setup e ícones. |
| `tests/` | Suíte de pytest e pytest-qt com fixtures de CLI falsa. |
| `docs/superpowers/specs/` | Documentos de design (app 0.3.0, feedback 0.4.0). |
| `docs/superpowers/plans/` | Plano de implementação tarefa a tarefa. |

## Links

- Versões publicadas do app: <https://github.com/jparedesDS/cleanyourmail-app/releases/latest>
- Skill e CLI: <https://github.com/jparedesDS/cleanyourmail>
- Site: <https://cleanyourmail.org/>
- Modelo de segurança: <https://github.com/jparedesDS/cleanyourmail/blob/master/docs/SAFETY.md>

## ❤️ Apoie

Se este projeto for útil para você, você pode apoiar meu trabalho no Ko-fi ou no Buy Me a Coffee ☕

<a href="https://ko-fi.com/jparedesds" target="_blank"><img src="https://storage.ko-fi.com/cdn/kofi2.png?v=6" alt="Support me on Ko-fi" width="222"/></a> <a href="https://buymeacoffee.com/jparedesds" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="200"/></a>

## Licença

MIT. Veja [LICENSE](LICENSE).

---

<div align="center">
  <sub>Built and maintained by <a href="https://jparedesds.com/">jparedesDS.com</a> · <a href="https://huggingface.co/jparedesDS">Hugging Face</a> · <a href="https://github.com/jparedesDS">GitHub</a></sub>
</div>
