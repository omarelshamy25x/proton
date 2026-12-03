# Distribuindo um app Proton como um único executável (PyInstaller)

🇺🇸 [English](pyinstaller.md)

Um app Proton é um script Python mais arquivos HTML/CSS/JS, então o executável precisa levar os
dois. Um exemplo funcionando está em [`examples/packaged`](../examples/packaged).

```bash
pip install proton pyinstaller        # ou: pip install -e . pyinstaller (no clone)
cd examples/packaged
pyinstaller --onefile --name packaged-demo \
  --add-data "index.html:." --add-data "style.css:." \
  --collect-data proton \
  main.py
```

No **Windows** o separador do `--add-data` é `;` em vez de `:`: `--add-data "index.html;."`.

## O que precisa entrar no pacote

1. **Suas páginas** (HTML, CSS, JS, imagens): um `--add-data "origem:destino"` por arquivo ou pasta
   (`--add-data "web:web"` copia a pasta inteira).
2. **O script do Proton**, `proton/static/main.js`: o `--collect-data proton` inclui. Sem ele a
   janela abre, mas a página nunca conecta (sem `signal()` nem `get_*`). Se você roda o PyInstaller
   sobre uma pasta de código não instalada, use `--add-data "caminho/proton/static:proton/static"`.

## Achando as páginas em tempo de execução

Em um build de um arquivo só, o PyInstaller extrai tudo para uma pasta temporária e a expõe em
`sys._MEIPASS`. Resolva o HTML a partir dela quando estiver congelado, e da pasta do script caso
contrário:

```python
import os
import sys

def resource_path(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)

app = Proton(resource_path("index.html"))
```

## Observações

- **Windows:** gere no Windows para ter um `.exe`. Use `--noconsole` para esconder o console.
- **Linux:** gere no Linux; a máquina de destino precisa de um navegador baseado em Chromium.
- **Navegador:** o Proton abre o navegador do sistema em modo app; o executável não leva um junto.
- Páginas que usam `../` para chegar a pastas irmãs precisam de `root=` em `Proton(...)` (veja a
  [referência da API](api.pt-BR.md)) e da mesma estrutura de pastas dentro do pacote.
