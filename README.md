# 🏗️ Universal Python Cross-Compiler

Sistema de cross-compilation **reutilizável** para qualquer projeto Python.

---

## 🎯 Objetivo

Compilar projetos Python para **Windows, Linux e macOS** usando uma configuração JSON simples.

---

## 📁 Estrutura

```
py-crossbuilder/
├── build_config.json     # Configuração do projeto alvo
├── build.py             # Script principal de build
├── build.sh             # Wrapper Linux/macOS
├── build.bat            # Wrapper Windows
├── README.md            # Esta documentação
│
├── build/               # Arquivos temporários (criado automaticamente)
├── dist/                # Executáveis compilados (criado automaticamente)
└── release/             # Releases organizados por plataforma
    ├── windows/
    ├── linux/
    └── macos/
```

---

## ⚙️ Configuração

Edite `build_config.json` para apontar para seu projeto:

```json
{
  "project_name": "MeuApp",
  "project_dir": "../meu-projeto",
  "main_script": "main.py",
  "icon": "icon.ico", # Caminho do ícone (relativo a project_dir)
  
  "build_options": {
    "onefile": true,   // Gerar um único executável (default: true)
    "windowed": true,  // Aplicação GUI sem console (default: false)
    "console": false   // Aplicação CLI com console (apenas se windowed=false)
  },
  
  "dependencies": [
    "pandas",
    "PyQt6"
  ],
  
  "hidden_imports": [ // Módulos que PyInstaller não detecta automaticamente
    "pandas._libs.tslibs.timedeltas"
  ],
  "hidden_imports_nuitka": [ // Módulos que Nuitka precisa incluir explicitamente
    "PyQt6.QtCore"
  ],
  
  "exclude_modules": [ // Módulos a serem excluídos para reduzir o tamanho
    "tkinter",
    "test",
    "unittest"
  ],
  
  "data_files": [ // Arquivos/pastas adicionais para incluir no executável
    "config.json",
    "assets/icon.png",
    "templates/"
  ],
  
  "platforms": {
    "windows": {
      "enabled": true,
      "output_name": "MeuApp.exe"
    },
    "linux": {
      "enabled": true,
      "output_name": "MeuApp"
    }
  }
}
```

### Campos Importantes:

- **project_name**: Nome do seu aplicativo.
- **project_dir**: Caminho (relativo ao `py-crossbuilder` ou absoluto) para a pasta raiz do seu projeto Python.
- **main_script**: Nome do arquivo Python principal que inicia seu aplicativo (ex: `main.py`).
- **icon**: Caminho para o arquivo de ícone (ex: `.ico` para Windows, `.png` para Linux/macOS) **relativo ao `project_dir`**.
- **analysis_paths**: Lista de pastas (relativas ao `project_dir`) que o builder deve verificar para encontrar módulos locais. Essencial se seu projeto adiciona pastas ao `sys.path`.
- **build_options**: Opções gerais para o processo de build:
    - **onefile**: `true` para gerar um único arquivo executável (default: `true`).
    - **windowed**: `true` para uma aplicação GUI sem janela de console (default: `false`).
    - **console**: `true` para uma aplicação CLI com janela de console (só é relevante se `windowed` for `false`).
- **dependencies**: Lista de pacotes Python que seu projeto depende (serão instalados no ambiente virtual).
- **hidden_imports**: Lista de módulos que o **PyInstaller** pode não detectar automaticamente e precisam ser incluídos explicitamente.
- **hidden_imports_nuitka**: Lista de módulos que o **Nuitka** precisa incluir explicitamente (usa `--include-module`).
- **exclude_modules**: Lista de módulos que devem ser excluídos do build para reduzir o tamanho final do executável.
- **data_files**: Lista de arquivos ou diretórios adicionais (caminhos relativos ao `project_dir`) que precisam ser incluídos no executável. O sistema tentará incluí-los de forma inteligente para ambos os builders.
- **platforms**: Objeto que define as configurações de build para cada plataforma (windows, linux, macos).
    - **enabled**: `true` para habilitar o build para esta plataforma.
    - **output_name**: Nome do arquivo de saída gerado para esta plataforma (ex: `MeuApp.exe`, `MeuApp`).

---

## 🚀 Uso

### Linux/macOS:

```bash
# Build com PyInstaller (padrão)
./build.sh

# Build com Nuitka (mais rápido)
./build.sh --builder nuitka

# Limpar arquivos de build
./build.sh --clean
```

### Windows:

```batch
REM Build com PyInstaller (padrão)
build.bat

REM Build com Nuitka
build.bat --builder nuitka

REM Limpar
build.bat --clean
```

### Python direto:

```bash
python build.py
python build.py --builder nuitka
python build.py --clean
```

---

## 📦 Builders Suportados

### 1. PyInstaller (padrão)
- ✅ Mais compatível
- ✅ Fácil de usar
- ✅ Suporta praticamente tudo
- ⚠️ Executável ~80-150 MB
- ⚠️ Startup mais lento

### 2. Nuitka
- ✅ Executável menor (~40-60 MB)
- ✅ Startup mais rápido
- ✅ Performance melhor
- ⚠️ Compilação mais demorada
- ⚠️ Pode ter issues com algumas libs

---

## 📊 Exemplo de Uso

### 1. Configurar para o projeto "escala-google-calendar":

```json
{
  "project_name": "EscalaCalendario",
  "project_dir": "../escala-google-calendar",
  "main_script": "escala_gui_qt.py",
  
  "dependencies": [
    "pandas",
    "openpyxl",
    "PyQt6"
  ],
  
  "platforms": {
    "windows": { "enabled": true },
    "linux": { "enabled": true }
  }
}
```

### 2. Compilar:

```bash
./build.sh
```

### 3. Resultado:

```
release/
├── windows/
│   └── EscalaCalendario.exe    (~80 MB)
└── linux/
    └── EscalaCalendario         (~85 MB)
```

---

## 🎨 Recursos

### ✅ Configuração JSON
- Sem editar código
- Reutilizável para qualquer projeto
- Versionável

### ✅ Multi-plataforma
- Windows (.exe)
- Linux (binary)
- macOS (.app) - experimental

### ✅ Múltiplos Builders
- PyInstaller
- Nuitka
- Fácil adicionar mais

### ✅ Organização Automática
- Separa builds por plataforma
- Copia README automaticamente
- Limpa arquivos temporários

---

## 🔧 Opções Avançadas

### Hidden Imports (PyInstaller)

Para libs que não são detectadas automaticamente pelo PyInstaller:

```json
"hidden_imports": [
  "pandas._libs.tslibs.timedeltas",
  "PyQt6.QtCore"
]
```

### Hidden Imports (Nuitka)

Para libs que Nuitka precisa incluir explicitamente (usa `--include-module`):

```json
"hidden_imports_nuitka": [
  "PyQt6.QtCore"
]
```

### Excluir Módulos

Para reduzir tamanho do executável. O PyInstaller usa `--exclude-module` e o Nuitka usa `--nofollow-imports`.

```json
"exclude_modules": [
  "tkinter",
  "test",
  "unittest",
  "matplotlib"
]
```

### Data Files

Incluir arquivos e diretórios adicionais necessários para o seu aplicativo. Os caminhos são relativos ao `project_dir`.

-   Para **PyInstaller**:
    -   Arquivos: `--add-data "caminho/arquivo.ext:."` (copia para a raiz do executável)
    -   Diretórios: `--add-data "caminho/pasta:pasta"` (copia a pasta e seu conteúdo)
-   Para **Nuitka**:
    -   Arquivos: `--include-data-file="caminho/arquivo.ext=arquivo.ext"` (copia o arquivo)
    -   Diretórios: `--include-package="caminho/pasta"` (inclui a pasta como um pacote)

Exemplo:
```json
"data_files": [
  "config.json",
  "assets/icon.png",
  "templates/"
]
```

---

## 📝 Workflow Completo

### 1. Novo Projeto

```bash
# Copiar template
cp build_config.json build_config_meu_projeto.json

# Editar configuração
nano build_config_meu_projeto.json

# Build
python build.py --config build_config_meu_projeto.json
```

### 2. Manter Múltiplos Projetos

```
py-crossbuilder/
├── build_config_escala.json
├── build_config_ffmbeater.json
├── build_config_outro_app.json
└── build.py
```

Compilar cada um:
```bash
python build.py --config build_config_escala.json
python build.py --config build_config_ffmbeater.json
```

---

## 🆚 Comparação com FFMbeater

| Aspecto | FFMbeater | py-crossbuilder |
|---------|-----------|-----------------|
| **Acoplamento** | Interno ao projeto | ✅ Externo/Reutilizável |
| **Configuração** | Hardcoded | ✅ JSON |
| **Multi-projeto** | ❌ Não | ✅ Sim |
| **Manutenção** | Por projeto | ✅ Centralizada |

---

## 🎯 Use Cases

### ✅ Distribuir apps Python
- GUI apps (PyQt, Tkinter)
- CLI tools
- Scripts com dependências

### ✅ CI/CD
- Build automático
- Release para GitHub
- Distribuição multi-plataforma

### ✅ Empresa/Equipe
- Padronizar builds
- Compartilhar configurações
- Versionamento de builds

---

## 🐛 Troubleshooting

Se o build falhar, verifique a saída do console. O script agora imprime mensagens de erro mais detalhadas, incluindo `stdout` e `stderr` dos comandos executados.

### Build falha com "Module not found":
→ **PyInstaller**: Adicione o módulo em `hidden_imports` no `build_config.json`.
→ **Nuitka**: Adicione o módulo em `hidden_imports_nuitka` (usando o formato de módulo Python, ex: `PyQt6.QtCore`) ou considere usar os plugins do Nuitka se for uma biblioteca complexa (ex: `--enable-plugin=pyqt6`).

### Executável muito grande:
→ Use `exclude_modules` para remover libs não usadas (ex: `tkinter`, `test`, `unittest`).
→ Considere usar Nuitka, que geralmente gera executáveis menores e mais rápidos.

### Não funciona no Windows (build feito no Linux/macOS):
→ Lembre-se: cross-compilation real de binários Python geralmente requer que o build seja feito na plataforma alvo. Use VMs ou Docker para builds de Windows em sistemas Linux/macOS.

### Erro ao importar PyQt6:
→ Certifique-se de que `PyQt6` esteja na lista de `dependencies`.
→ Para **Nuitka**: Adicione `--enable-plugin=pyqt6` na configuração ou use `hidden_imports_nuitka` para módulos específicos.
→ Para **PyInstaller**: Adicione os módulos necessários em `hidden_imports` (ex: `"PyQt6.QtCore", "PyQt6.QtWidgets", "PyQt6.QtGui"`).

---

## 📚 Documentação

- [PyInstaller Docs](https://pyinstaller.org/)
- [Nuitka Docs](https://nuitka.net/)

---

## 🚀 Próximos Passos

1. **Teste com seu projeto**:
   ```bash
   cp build_config.json build_config_teste.json
   # Editar build_config_teste.json
   ./build.sh --config build_config_teste.json
   ```

2. **Customize**: Ajuste as opções no JSON

3. **Distribua**: Envie os executáveis de `release/`

---

**Pronto para compilar qualquer projeto Python!** 🎉

