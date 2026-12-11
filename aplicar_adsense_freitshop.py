"""Aplica a integração e a política de privacidade no código do FreitShop.
Execute na raiz do repositório, depois de extrair privacidade.html na mesma pasta.
"""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent


def replace_once(path: Path, old: str, new: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    if new in text:
        print(f"OK: {label} já aplicado.")
        return
    count = text.count(old)
    if count != 1:
        raise SystemExit(
            f"Não foi possível aplicar {label}: esperado encontrar o trecho uma vez, encontrado {count}. "
            f"Nenhuma alteração adicional foi feita neste arquivo."
        )
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    print(f"OK: {label} aplicado.")


server = ROOT / "server.py"
index = ROOT / "index.html"
settings = ROOT / "site_management.py"
privacy_source = ROOT / "privacidade.html"

for required in (server, index, settings, privacy_source):
    if not required.is_file():
        raise SystemExit(f"Arquivo obrigatório não encontrado: {required.name}")

# Publica a política na mesma origem, com caminhos usuais.
replace_once(
    server,
    "files={'/acessos':('visits.html','text/html; charset=utf-8'),",
    "files={'/privacidade':('privacidade.html','text/html; charset=utf-8'),'/privacidade/':('privacidade.html','text/html; charset=utf-8'),'/privacidade.html':('privacidade.html','text/html; charset=utf-8'),'/acessos':('visits.html','text/html; charset=utf-8'),",
    "rota pública /privacidade",
)

# Mostra o link da política no rodapé mesmo antes de os anúncios serem habilitados.
replace_once(
    index,
    '<a id="privacyLink" hidden class="inline-block text-purple-300 underline mt-3">Privacidade</a>',
    '<a id="privacyLink" href="/privacidade" class="inline-block text-purple-300 underline mt-3">Política de Privacidade</a>',
    "link de privacidade no rodapé",
)

# Mantém os valores definidos no Render como fonte de configuração do deploy;
# evita que valores antigos do banco administrativo sobrescrevam os IDs atuais.
replace_once(
    settings,
    "    with closing(admin.connect()) as db:\n        values.update(db.execute('SELECT name,value FROM site_settings'))\n    return values",
    "    with closing(admin.connect()) as db:\n        values.update(db.execute('SELECT name,value FROM site_settings'))\n    # Variáveis do Render têm precedência sobre configurações antigas do banco.\n    for key, variable in ENV.items():\n        if variable in os.environ:\n            values[key] = os.environ[variable].strip()\n    return values",
    "prioridade das variáveis AdSense do Render",
)

print("\nConcluído. Revise privacidade.html e depois faça commit/push dos quatro arquivos:")
print("  server.py, index.html, site_management.py, privacidade.html")
print("O Render fará deploy automático quando a branch main receber o commit.")
