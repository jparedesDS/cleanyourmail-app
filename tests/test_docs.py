"""Release docs must describe the fail-safe updater and the settings contract.

Every README is checked so a corrected English sentence cannot drift back in a
translation. The claims here are the ones the final review found false: the old
installer-failure fallback, the request count and the omitted update timestamp.
"""

from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
READMES = sorted(ROOT.glob("README*.md"))

OLD_INSTALLER_FAILURE_CLAIMS = (
    "If the installer cannot finish, the old app reopens and the banner offers "
    "Open GitHub.",
    "Si el instalador no termina, la app anterior se vuelve a abrir y el aviso "
    "ofrece Abrir GitHub.",
    "Wenn der Installer nicht abschließt, öffnet sich die alte App wieder und "
    "das Banner bietet Open GitHub an.",
    "Si l'installateur n'aboutit pas, l'ancienne app se rouvre et la bannière "
    "propose Open GitHub.",
    "Se l'installer non termina, la vecchia app si riapre e il banner propone "
    "Open GitHub.",
    "Se o instalador não concluir, o app antigo reabre e o banner oferece "
    "Open GitHub.",
    "インストーラーが完了しない場合、以前のアプリが再起動し、バナーに "
    "Open GitHub が表示されます。",
    "설치 프로그램이 완료되지 않으면 이전 앱이 다시 열리고 배너에 "
    "Open GitHub가 표시됩니다.",
    "如果安装程序未能完成，旧版应用会重新打开，横幅会提供 Open GitHub。",
    "如果安裝程式未能完成，舊版應用程式會重新開啟，橫幅會提供 Open GitHub。",
)

START_FAILURE_BY_README = {
    "README.md": "If the update helper cannot start",
    "README.es.md": "Si el asistente de actualización no puede iniciarse",
    "README.de.md": "Kann der Update-Helfer nicht starten",
    "README.fr.md": "Si l’assistant de mise à jour ne peut pas démarrer",
    "README.it.md": "Se l'helper di aggiornamento non può partire",
    "README.pt-BR.md": "Se o assistente de atualização não puder iniciar",
    "README.ja.md": "更新ヘルパーを開始できない場合",
    "README.ko.md": "업데이트 도우미를 시작할 수 없으면",
    "README.zh-CN.md": "如果更新助手无法启动",
    "README.zh-TW.md": "如果更新助手無法啟動",
}

OLD_BLANKET_FAILURE_CLAIMS = (
    "A failure leaves the app open and usable.",
    "Un fallo deja la app abierta y usable.",
    "Ein Fehler lässt die App geöffnet und nutzbar.",
    "Un échec laisse l’app ouverte et utilisable.",
    "Un errore lascia l'app aperta e utilizzabile.",
    "Uma falha deixa o app aberto e utilizável.",
    "失敗してもアプリは開いたまま使えます。",
    "실패해도 앱은 열린 상태로 계속 사용할 수 있습니다.",
    "失败不会关闭应用，仍可继续使用。",
    "失敗不會關閉應用程式，仍可繼續使用。",
)


def _flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split()).replace("**", "")


@pytest.mark.parametrize("readme", READMES, ids=lambda path: path.name)
def test_every_readme_describes_the_installer_failures_accurately(readme):
    text = _flat(readme)

    for old_claim in OLD_INSTALLER_FAILURE_CLAIMS:
        assert old_claim not in text, f"stale installer-failure claim in {readme.name}"
    assert "GitHub" in text
    assert START_FAILURE_BY_README[readme.name] in text, (
        f"missing start-failure fallback in {readme.name}"
    )


@pytest.mark.parametrize("readme", READMES, ids=lambda path: path.name)
def test_every_readme_drops_the_blanket_open_and_usable_claim(readme):
    text = _flat(readme)

    for old_claim in OLD_BLANKET_FAILURE_CLAIMS:
        assert old_claim not in text, f"stale blanket failure claim in {readme.name}"


def test_the_readme_project_layout_names_the_auto_update_spec():
    assert "0.6.0 auto-update" in _flat(ROOT / "README.md")


def test_security_docs_count_the_confirmed_update_assets():
    for relative in (
        "README.md",
        "SECURITY.md",
        "docs/ARCHITECTURE.md",
        "docs/THREAT_MODEL.md",
    ):
        text = _flat(ROOT / relative).lower()
        assert "two requests" not in text, relative
        assert "two public" in text, relative


def test_security_docs_mention_the_last_update_check_in_settings():
    architecture = _flat(ROOT / "docs" / "ARCHITECTURE.md").lower()
    threat_model = _flat(ROOT / "docs" / "THREAT_MODEL.md").lower()

    assert "last_update_check" in architecture
    assert "last_update_check" in threat_model


def test_architecture_documents_the_helper_handshake_and_system32_tools():
    text = _flat(ROOT / "docs" / "ARCHITECTURE.md").lower()

    assert "start marker" in text
    assert "system32" in text


VERIFIED_PUBLISHER = (
    "verified publisher",
    "editor verificado",
    "verifizierten Herausgeber",
    "éditeur vérifié",
    "editore verificato",
    "検証済みの発行元",
    "확인된 게시자",
    "已验证的发布者",
    "已驗證的發行者",
)
DOCS = [
    *READMES,
    ROOT / "SECURITY.md",
    ROOT / "THIRD_PARTY_NOTICES.md",
    ROOT / "docs" / "ARCHITECTURE.md",
    ROOT / "docs" / "THREAT_MODEL.md",
    ROOT / "src" / "cleanyourmail_app" / "i18n" / "en.json",
    ROOT / "src" / "cleanyourmail_app" / "i18n" / "es.json",
]
OUTLOOK_BY_README = {
    "README.md": "Outlook.com and Hotmail work through Microsoft sign-in (Microsoft Graph). Microsoft 365 work or school accounts may work if your organization allows it.",
    "README.es.md": "Outlook.com y Hotmail funcionan con el inicio de sesión de Microsoft (Microsoft Graph). Las cuentas de trabajo o escuela de Microsoft 365 pueden funcionar si tu organización lo permite.",
    "README.de.md": "Outlook.com und Hotmail funktionieren über die Microsoft-Anmeldung (Microsoft Graph). Microsoft-365-Konten für Arbeit oder Schule können funktionieren, wenn deine Organisation es erlaubt.",
    "README.fr.md": "Outlook.com et Hotmail fonctionnent avec la connexion Microsoft (Microsoft Graph). Les comptes professionnels ou scolaires Microsoft 365 peuvent fonctionner si votre organisation l’autorise.",
    "README.it.md": "Outlook.com e Hotmail funzionano con l'accesso Microsoft (Microsoft Graph). Gli account di lavoro o scuola Microsoft 365 possono funzionare se la tua organizzazione lo consente.",
    "README.pt-BR.md": "Outlook.com e Hotmail funcionam com o login da Microsoft (Microsoft Graph). Contas de trabalho ou escola do Microsoft 365 podem funcionar se a sua organização permitir.",
    "README.ja.md": "Outlook.com と Hotmail は Microsoft サインイン（Microsoft Graph）で動作します。Microsoft 365 の職場または学校アカウントは、組織が許可している場合に動作することがあります。",
    "README.ko.md": "Outlook.com과 Hotmail은 Microsoft 로그인(Microsoft Graph)으로 작동합니다. Microsoft 365 회사 또는 학교 계정은 조직에서 허용하는 경우 작동할 수 있습니다.",
    "README.zh-CN.md": "Outlook.com 和 Hotmail 可通过 Microsoft 登录（Microsoft Graph）使用。Microsoft 365 工作或学校账户在贵组织允许的情况下可能可用。",
    "README.zh-TW.md": "Outlook.com 與 Hotmail 可透過 Microsoft 登入（Microsoft Graph）使用。Microsoft 365 工作或學校帳戶在貴組織允許的情況下可能可用。",
}


@pytest.mark.parametrize("path", DOCS, ids=lambda path: path.name)
def test_no_doc_claims_a_verified_publisher(path):
    text = _flat(path).lower()

    for phrase in VERIFIED_PUBLISHER:
        assert phrase.lower() not in text, f"{phrase!r} in {path.name}"


@pytest.mark.parametrize("readme", READMES, ids=lambda path: path.name)
def test_every_readme_names_sidecar_2_0_1_and_app_0_7_0(readme):
    text = _flat(readme)

    assert "`2.0.1`" in text and "0.7.1" in text
    assert "1.3.0" not in text and "0.6.1" not in text
    assert "CleanYourMail-Setup-0.7.1.exe" in text


@pytest.mark.parametrize("readme", READMES, ids=lambda path: path.name)
def test_every_readme_says_outlook_works_and_365_is_conditional(readme):
    assert OUTLOOK_BY_README[readme.name] in _flat(readme)


def test_third_party_notices_name_cli_v2_0_1():
    text = _flat(ROOT / "THIRD_PARTY_NOTICES.md")

    assert "v2.0.1" in text and "v1.3.0" not in text
    assert "CleanYourMail-Setup-0.7.1.exe" in text


@pytest.mark.parametrize("name", ["SECURITY.md", "docs/ARCHITECTURE.md", "docs/THREAT_MODEL.md"])
def test_security_docs_name_the_2_0_1_sidecar_not_1_3_0(name):
    text = _flat(ROOT / name)

    assert "2.0.1" in text and "1.3.0" not in text


@pytest.mark.parametrize("name", ["en.json", "es.json"])
def test_no_in_app_text_names_cli_1_3_0(name):
    text = _flat(ROOT / "src" / "cleanyourmail_app" / "i18n" / name)

    assert "1.3.0" not in text and "later sidecar release" not in text
    assert "versión posterior del sidecar" not in text
