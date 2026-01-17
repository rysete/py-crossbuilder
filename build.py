#!/usr/bin/env python3
"""
Universal Python Cross-Compiler
Compila projetos Python para Windows, Linux e macOS
"""

import json
import os
import sys
import subprocess
import shutil
from pathlib import Path

class CrossBuilder:
    def __init__(self, config_file="build_config.json"):
        self.config_file = config_file
        self.config = {} # Initialize config
        if not self.load_config():
            sys.exit(1) # Exit if config loading failed
        
        self.builder_dir = Path(__file__).parent.absolute()
        self.venv_dir = self.builder_dir / "venv"
        self.venv_python = self.venv_dir / "Scripts" / "python" if sys.platform == "win32" else self.venv_dir / "bin" / "python"
        # project_dir resolution moved to validate_project to use _get_config_value
        
    def _get_config_value(self, key, default=None, required=False):
        """
        Safely gets a configuration value.
        Handles a simple string key or a list of keys for nested access.
        """
        if isinstance(key, list):
            # Nested access
            current_level = self.config
            for k in key:
                if isinstance(current_level, dict) and k in current_level:
                    current_level = current_level[k]
                else:
                    # Key path does not exist
                    if default is not None:
                        return default
                    if required:
                        print(f"❌ Erro na configuração: Chave aninhada '{" -> ".join(key)}' está faltando em {self.config_file}")
                    return None
            return current_level
        else:
            # Simple key access
            if key in self.config:
                return self.config[key]
            
            if default is not None:
                return default
            
            if required:
                print(f"❌ Erro na configuração: Chave '{key}' está faltando em {self.config_file}")
                return None
            
            return None

    def load_config(self):
        """Carrega configuração do projeto"""
        if not os.path.exists(self.config_file):
            print(f"❌ Erro: Arquivo de configuração '{self.config_file}' não encontrado!")
            return False
        
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        except json.JSONDecodeError:
            print(f"❌ Erro: Arquivo de configuração '{self.config_file}' está mal formatado (JSON inválido)!")
            return False
        
        project_name = self._get_config_value('project_name', required=True)
        if project_name is None: return False
        
        print(f"✅ Configuração carregada: {project_name}")
        return True
    
    def validate_project(self):
        """Valida se o projeto existe e resolve o caminho do projeto"""
        project_dir_str = self._get_config_value('project_dir', required=True)
        main_script_str = self._get_config_value('main_script', required=True)
        
        if project_dir_str is None or main_script_str is None:
            return False
            
        self.project_dir = self.builder_dir / project_dir_str
        self.project_dir = self.project_dir.resolve()
        
        main_script = self.project_dir / main_script_str
        
        if not self.project_dir.exists():
            print(f"❌ Erro: Diretório do projeto não encontrado: {self.project_dir}")
            return False
        
        if not main_script.exists():
            print(f"❌ Erro: Script principal não encontrado: {main_script}")
            return False
        
        print(f"✅ Projeto validado: {self.project_dir}")
        return True
    
    def create_venv(self):
        """Cria o ambiente virtual se não existir."""
        print("\n🌐 Verificando/Criando ambiente virtual...")
        if not self.venv_dir.exists():
            print(f"   Criando ambiente virtual em: {self.venv_dir}")
            cmd = [sys.executable, "-m", "venv", str(self.venv_dir)]
            if not self._run_command(cmd, error_message="Falha ao criar ambiente virtual"):
                return False
            # Upgrade pip in the new venv
            print("   Atualizando pip no ambiente virtual...")
            cmd_upgrade_pip = [str(self.venv_python), "-m", "pip", "install", "--upgrade", "pip"]
            if not self._run_command(cmd_upgrade_pip, error_message="Falha ao atualizar pip no ambiente virtual"):
                return False
            print("✅ Ambiente virtual criado e pip atualizado.")
        else:
            print("✅ Ambiente virtual já existe.")
        return True
        """Helper to run a shell command, capture output, and report errors."""
        print(f"   Running: {' '.join(cmd)}")
        try:
            result = subprocess.run(
                cmd,
                cwd=cwd if cwd else self.builder_dir,
                capture_output=True,
                text=True,
                check=False # Don't raise CalledProcessError automatically
            )
            if result.returncode != 0:
                print(f"❌ {error_message} (Exit Code: {result.returncode})")
                if result.stdout:
                    print("--- Stdout ---")
                    print(result.stdout)
                if result.stderr:
                    print("--- Stderr ---")
                    print(result.stderr)
                return False
            
            # Optional: print stdout/stderr for success if verbose or if there's any output
            if result.stdout:
                print("--- Stdout ---")
                print(result.stdout)
            if result.stderr:
                print("--- Stderr ---")
                print(result.stderr)

            return True
        except FileNotFoundError:
            print(f"❌ Erro: Comando '{cmd[0]}' não encontrado. Verifique se está instalado e no PATH.")
            return False
        except Exception as e:
            print(f"❌ Erro inesperado ao executar comando: {e}")
            return False

    def _run_command(self, cmd, cwd=None, error_message="Comando falhou"):
        """Helper to run a shell command, capture output, and report errors."""
        print(f"   Running: {' '.join(cmd)}")
        try:
            result = subprocess.run(
                cmd,
                cwd=cwd if cwd else self.builder_dir,
                capture_output=True,
                text=True,
                check=False # Don't raise CalledProcessError automatically
            )
            if result.returncode != 0:
                print(f"❌ {error_message} (Exit Code: {result.returncode})")
                if result.stdout:
                    print("--- Stdout ---")
                    print(result.stdout)
                if result.stderr:
                    print("--- Stderr ---")
                    print(result.stderr)
                return False
            
            # Optional: print stdout/stderr for success if verbose or if there's any output
            if result.stdout:
                print("--- Stdout ---")
                print(result.stdout)
            if result.stderr:
                print("--- Stderr ---")
                print(result.stderr)

            return True
        except FileNotFoundError:
            print(f"❌ Erro: Comando '{cmd[0]}' não encontrado. Verifique se está instalado e no PATH.")
            return False
        except Exception as e:
            print(f"❌ Erro inesperado ao executar comando: {e}")
            return False

    def install_dependencies(self):
        """Instala dependências do projeto."""
        print("\n📦 Instalando e verificando dependências...")
        
        if not self.create_venv():
            return False
            
        dependencies = self._get_config_value('dependencies', default=[])
        
        for dep in dependencies:
            print(f"   Instalando {dep}...")
            # Use the venv's python executable
            cmd = [str(self.venv_python), "-m", "pip", "install", "-q", dep]
            if not self._run_command(cmd, error_message=f"Falha ao instalar dependência '{dep}'"):
                return False
        
        print("✅ Dependências verificadas/instaladas")
        return True

    
    def install_builder(self, builder='pyinstaller'):
        """Instala ferramenta de build."""
        print(f"\n🔧 Verificando/Instalando {builder}...")
        
        # Use the venv's python executable
        cmd = [str(self.venv_python), "-m", "pip", "install", "-q", builder]
        if not self._run_command(cmd, error_message=f"Falha ao instalar builder '{builder}'"):
            return False
        print(f"✅ {builder} instalado")
        return True
    
    def build_pyinstaller(self, platform='current'):
        """Build com PyInstaller"""
        print(f"\n🏗️  Compilando com PyInstaller para {platform}...")
        
        # Preparar comando
        cmd = [
            str(self.venv_python), "-m", "PyInstaller",
            "--clean",
            "--noconfirm"
        ]
        
        # Opções básicas
        if self._get_config_value(['build_options', 'onefile'], default=True):
            cmd.append("--onefile")
        
        if self._get_config_value(['build_options', 'windowed'], default=False):
            cmd.append("--windowed")
        elif not self._get_config_value(['build_options', 'console'], default=False):
            cmd.append("--noconsole")
        
        # Nome do output
        output_name = self._get_config_value('project_name')
        platform_output_name = self._get_config_value(['platforms', platform, 'output_name'], default=None)
        if platform_output_name and not platform_output_name.endswith('.flatpak'):
            output_name = platform_output_name
        
        cmd.extend(["--name", output_name.replace('.exe', '')])
        
        # Icon
        icon_path = self._get_config_value('icon')
        if icon_path and (self.project_dir / icon_path).exists():
            cmd.extend(["--icon", str(self.project_dir / icon_path)])
        
        # Analysis Paths
        for path in self._get_config_value('analysis_paths', default=[]):
            full_path = self.project_dir / path
            if full_path.exists():
                cmd.extend(["--paths", str(full_path)])
            else:
                print(f"⚠️ Aviso: Caminho de análise não encontrado e será ignorado: {full_path}")

        # Hidden imports
        for imp in self._get_config_value('hidden_imports', default=[]):
            cmd.extend(["--hidden-import", imp])
        
        # Exclude modules
        for exc in self._get_config_value('exclude_modules', default=[]):
            cmd.extend(["--exclude-module", exc])
        
        # Data files
        for data in self._get_config_value('data_files', default=[]):
            data_path = self.project_dir / data
            if data_path.exists():
                # PyInstaller expects 'source;destination' or 'source:destination'
                # Path(data).is_absolute() should not be necessary here as data is relative to project_dir
                # and PyInstaller will find it.
                if data_path.is_dir():
                    # For directories, add recursively
                    cmd.extend(["--add-data", f"{data_path}{os.pathsep}{Path(data).name}"])
                else:
                    cmd.extend(["--add-data", f"{data_path}{os.pathsep}."])
            else:
                print(f"⚠️ Aviso: Arquivo de dados não encontrado e será ignorado: {data_path}")
        
        # Diretório de trabalho
        cmd.extend(["--workpath", str(self.builder_dir / "build")])
        cmd.extend(["--distpath", str(self.builder_dir / "dist")])
        cmd.extend(["--specpath", str(self.builder_dir)])
        
        # Script principal
        main_script = self.project_dir / self._get_config_value('main_script')
        cmd.append(str(main_script))
        
        print(f"🔨 Comando: {' '.join(cmd)}")
        print()
        
        # Executar
        if not self._run_command(cmd, cwd=str(self.project_dir), error_message="Erro no build com PyInstaller"):
            return False
        
        return True
    
    def build_nuitka(self, platform='current'):
        """Build com Nuitka (mais rápido)"""
        print(f"\n🏗️  Compilando com Nuitka para {platform}...")
        
        cmd = [
            str(self.venv_python), "-m", "nuitka",
            "--standalone",
            # Nuitka --onefile is for experimental and might not be desired for all builds
            # if self._get_config_value(['build_options', 'onefile'], default=True) else ""
        ]
        
        if self._get_config_value(['build_options', 'onefile'], default=True):
            cmd.append("--onefile")
        
        if self._get_config_value(['build_options', 'windowed'], default=False):
            cmd.append("--windows-disable-console")
        
        # Enable Nuitka plugins from config
        for plugin in self._get_config_value('nuitka_plugins', default=[]):
            cmd.append(f"--enable-plugin={plugin}")
        
        # Output
        output_name = self._get_config_value('project_name')
        platform_output_name = self._get_config_value(['platforms', platform, 'output_name'], default=None)
        if platform_output_name:
            output_name = platform_output_name
        
        cmd.append(f"--output-filename={output_name}")
        cmd.append(f"--output-dir={self.builder_dir / 'dist'}")
        
        # Analysis Paths
        for path in self._get_config_value('analysis_paths', default=[]):
            full_path = self.project_dir / path
            if full_path.exists():
                cmd.append(f"--include-path={str(full_path)}")
            else:
                print(f"⚠️ Aviso: Caminho de análise não encontrado e será ignorado: {full_path}")
                
        # Hidden imports for Nuitka might be different or specified as plugins
        for imp in self._get_config_value('hidden_imports_nuitka', default=[]): # New config key for Nuitka specific
            cmd.append(f"--include-module={imp}")
        
        # Exclude modules
        for exc in self._get_config_value('exclude_modules', default=[]):
            cmd.append(f"--nofollow-import-to={exc}") # Nuitka's equivalent
            
        # Data files for Nuitka
        for data in self._get_config_value('data_files', default=[]):
            data_path = self.project_dir / data
            if data_path.exists():
                if data_path.is_dir():
                    # Nuitka expects --include-package for directories
                    cmd.append(f"--include-package={str(data_path)}")
                else:
                    cmd.append(f"--include-data-file={data_path}={Path(data).name}")
            else:
                print(f"⚠️ Aviso: Arquivo de dados não encontrado e será ignorado: {data_path}")

        # Script
        main_script = self.project_dir / self._get_config_value('main_script')
        cmd.append(str(main_script))
        
        print(f"🔨 Comando: {' '.join(cmd)}")
        print()
        
        if not self._run_command(cmd, cwd=str(self.project_dir), error_message="Erro no build com Nuitka"):
            return False
        
        return True
    
    def organize_release(self, platform):
        """Organiza arquivos de release"""
        print("\n📦 Organizando release...")
        
        release_dir = self.builder_dir / "release" / platform
        release_dir.mkdir(parents=True, exist_ok=True)
        
        dist_dir = self.builder_dir / "dist"
        
        for item in dist_dir.glob('*'):
            if item.is_dir():
                shutil.copytree(item, release_dir / item.name, dirs_exist_ok=True)
            else:
                shutil.copy2(item, release_dir / item.name)
            print(f"   ✓ {item.name} → {release_dir / item.name}")

        # Copiar README se existir
        readme_src = self.project_dir / "README.md"
        if readme_src.exists():
            shutil.copy2(readme_src, release_dir / "README.md")
            print(f"   ✓ README.md")
        
        print(f"\n✅ Release criado em: {release_dir}")
    
    def clean(self):
        """Limpa arquivos de build"""
        print("\n🧹 Limpando arquivos de build...")
        
        dirs_to_clean = [
            self.builder_dir / "build", # PyInstaller workpath
            self.builder_dir / "dist",  # PyInstaller/Nuitka distpath
            self.builder_dir / "__pycache__", # Python cache
            self.builder_dir / "flatpak_build",
            self.builder_dir / "release"
        ]
        
        for d in dirs_to_clean:
            if d.exists():
                try:
                    shutil.rmtree(d)
                    print(f"   ✓ Removido: {d.name}")
                except OSError as e:
                    print(f"❌ Erro ao remover diretório {d.name}: {e}")
        
        # Remover .spec files
        for spec in self.builder_dir.glob("*.spec"):
            try:
                spec.unlink()
                print(f"   ✓ Removido: {spec.name}")
            except OSError as e:
                print(f"❌ Erro ao remover arquivo {spec.name}: {e}")
        
        print("✅ Limpeza concluída")
    
    def _to_wine_path(self, path: Path) -> str:
        """Converts a Unix path to a Wine path."""
        try:
            # Use winepath utility to convert the path
            result = subprocess.run(
                ["winepath", "-w", str(path)],
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout.strip()
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            print(f"❌ Erro ao converter caminho para formato do Wine: {e}")
            print("   Verifique se 'wine' está instalado e acessível no seu PATH.")
            return ""

    def _run_command_wine(self, cmd, cwd=None, error_message="Comando falhou"):
        """Helper to run a shell command with wine, capture output, and report errors."""
        print(f"   Running: {' '.join(cmd)}")
        try:
            env = os.environ.copy()

            wine_prefix = self._get_config_value(["wine", "prefix"])
            if wine_prefix:
                env["WINEPREFIX"] = str(Path(wine_prefix).expanduser())

            mingw_path = self._get_config_value(["wine", "mingw_path"])
            if mingw_path and wine_prefix:
                wine_prefix_path = Path(wine_prefix).expanduser()
                drive_c_path = wine_prefix_path / "drive_c"
                
                mingw_path_in_linux = drive_c_path / mingw_path.replace("C:/", "").replace("C:\\", "")
                mingw_bin_path_in_linux = mingw_path_in_linux / "bin"
                
                env["PATH"] = f"{mingw_bin_path_in_linux}:{env.get('PATH', '')}"


            result = subprocess.run(
                cmd,
                cwd=cwd if cwd else self.builder_dir,
                capture_output=True,
                text=True,
                check=False, # Don't raise CalledProcessError automatically
                env=env,
            )
            if result.returncode != 0:
                print(f"❌ {error_message} (Exit Code: {result.returncode})")
                if result.stdout:
                    print("--- Stdout ---")
                    print(result.stdout)
                if result.stderr:
                    print("--- Stderr ---")
                    print(result.stderr)
                return False
            
            # Optional: print stdout/stderr for success if verbose or if there's any output
            if result.stdout:
                print("--- Stdout ---")
                print(result.stdout)
            if result.stderr:
                print("--- Stderr ---")
                print(result.stderr)

            return True
        except FileNotFoundError:
            print(f"❌ Erro: Comando '{cmd[0]}' não encontrado. Verifique se está instalado e no PATH.")
            return False
        except Exception as e:
            print(f"❌ Erro inesperado ao executar comando: {e}")
            return False

    def build_pyinstaller_wine(self, platform='windows'):
        """Build com PyInstaller usando Wine"""
        print(f"\n🏗️  Compilando com PyInstaller para {platform} usando Wine...")

        wine_python_path = self._get_config_value(["wine", "python_path"])
        if not wine_python_path:
            print("❌ Erro: 'wine_python_path' não configurado no arquivo de build.")
            return False

        # Preparar comando
        cmd = [
            "xvfb-run", "wine", wine_python_path, "-m", "PyInstaller",
            "--clean",
            "--noconfirm"
        ]

        # Opções básicas
        if self._get_config_value(['build_options', 'onefile'], default=True):
            cmd.append("--onefile")

        if self._get_config_value(['build_options', 'windowed'], default=False):
            cmd.append("--windowed")
        elif not self._get_config_value(['build_options', 'console'], default=False):
            cmd.append("--noconsole")

        # Nome do output
        output_name = self._get_config_value('project_name')
        platform_output_name = self._get_config_value(['platforms', platform, 'output_name'], default=None)
        if platform_output_name:
            output_name = platform_output_name

        cmd.extend(["--name", output_name.replace('.exe', '')])

        # Icon
        icon_path = self._get_config_value('icon')
        if icon_path and (self.project_dir / icon_path).exists():
            cmd.extend(["--icon", self._to_wine_path(self.project_dir / icon_path)])

        # Analysis Paths
        for path in self._get_config_value('analysis_paths', default=[]):
            full_path = self.project_dir / path
            if full_path.exists():
                cmd.extend(["--paths", self._to_wine_path(full_path)])
            else:
                print(f"⚠️ Aviso: Caminho de análise não encontrado e será ignorado: {full_path}")

        # Hidden imports
        for imp in self._get_config_value('hidden_imports', default=[]):
            cmd.extend(["--hidden-import", imp])

        # Exclude modules
        for exc in self._get_config_value('exclude_modules', default=[]):
            cmd.extend(["--exclude-module", exc])

        # Data files
        for data in self._get_config_value('data_files', default=[]):
            data_path = self.project_dir / data
            if data_path.exists():
                if data_path.is_dir():
                    cmd.extend(["--add-data", f"{self._to_wine_path(data_path)};{Path(data).name}"])
                else:
                    cmd.extend(["--add-data", f"{self._to_wine_path(data_path)};." ])
            else:
                print(f"⚠️ Aviso: Arquivo de dados não encontrado e será ignorado: {data_path}")

        # Diretório de trabalho
        cmd.extend(["--workpath", self._to_wine_path(self.builder_dir / "build")])
        cmd.extend(["--distpath", self._to_wine_path(self.builder_dir / "dist")])
        cmd.extend(["--specpath", self._to_wine_path(self.builder_dir)])

        # Script principal
        main_script = self.project_dir / self._get_config_value('main_script')
        cmd.append(self._to_wine_path(main_script))

        print(f"🔨 Comando: {' '.join(cmd)}")
        print()

        # Executar
        if not self._run_command_wine(cmd, cwd=str(self.project_dir), error_message="Erro no build com PyInstaller via Wine"):
            return False

        return True
    
    def build_flatpak(self, platform='linux'):
        """Build com Flatpak"""
        print(f"\n🏗️  Empacotando com Flatpak para {platform}...")

        try:
            import yaml
        except ImportError:
            print("   Instalando pyyaml...")
            cmd = [sys.executable, "-m", "pip", "install", "-q", "pyyaml"]
            if not self._run_command(cmd, error_message=f"Falha ao instalar dependência 'pyyaml'"):
                return False
            import yaml

        manifest_file = self.builder_dir / "org.ryse.CaniveteVoador.yml"
        if not manifest_file.exists():
            print(f"❌ Erro: Arquivo de manifesto Flatpak não encontrado: {manifest_file}")
            return False

        with open(manifest_file, 'r') as f:
            manifest = yaml.safe_load(f)
        
        app_id = manifest.get('app-id')
        if not app_id:
            print("❌ Erro: 'app-id' não encontrado no manifesto Flatpak.")
            return False

        build_dir = self.builder_dir / "flatpak_build"
        
        # Comando para construir o Flatpak
        cmd = [
            "flatpak-builder",
            str(build_dir),
            str(manifest_file),
            "--force-clean",
            "--install-deps-from=flathub"
        ]

        print(f"🔨 Comando: {' '.join(cmd)}")
        print()

        # flatpak-builder needs to be run from the directory containing the sources
        if not self._run_command(cmd, cwd=str(self.builder_dir), error_message="Erro ao empacotar com Flatpak"):
            return False
        
        # Comando para criar um bundle
        repo_dir = self.builder_dir / "flatpak_repo"
        repo_dir.mkdir(exist_ok=True)
        
        cmd_export = [
            "flatpak",
            "build-export",
            str(repo_dir),
            str(build_dir)
        ]
        
        if not self._run_command(cmd_export, cwd=str(self.builder_dir), error_message="Erro ao exportar o build do Flatpak"):
            return False

        bundle_name = self._get_config_value(['platforms', platform, 'output_name'])
        if not bundle_name.endswith(".flatpak"):
            bundle_name = f"{app_id}.flatpak"

        bundle_path = self.builder_dir / "dist" / bundle_name
        
        cmd_bundle = [
            "flatpak",
            "build-bundle",
            str(repo_dir),
            str(bundle_path),
            app_id
        ]
        
        print(f"🔨 Comando: {' '.join(cmd_bundle)}")
        print()
        
        if not self._run_command(cmd_bundle, cwd=str(self.builder_dir), error_message="Erro ao criar o bundle Flatpak"):
            return False
            
        print(f"✅ Bundle Flatpak criado em: {bundle_path}")
        return True

    def build_all(self, builder='pyinstaller', target_platform='all'):
        """Build para todas as plataformas habilitadas ou para uma plataforma específica."""
        print(f"\n{'='*60}")
        print(f"🚀 CROSS-COMPILATION: {self._get_config_value('project_name', default='Unknown Project')}")
        print(f"{ '='*60}")
        
        if not self.validate_project():
            print("❌ Validação do projeto falhou. Abortando.")
            return False
        
        if not self.install_dependencies():
            print("❌ Instalação de dependências falhou. Abortando.")
            return False
            
        if not self.install_builder(builder):
            print(f"❌ Instalação do builder '{builder}' falhou. Abortando.")
            return False
        
        platforms_config = self._get_config_value('platforms', default={})
        success_count = 0

        platforms_to_iterate = {}
        current_os_platform = None
        if sys.platform == 'win32':
            current_os_platform = 'windows'
        elif sys.platform == 'linux':
            current_os_platform = 'linux'
        elif sys.platform == 'darwin':
            current_os_platform = 'macos'

        if target_platform and target_platform not in ['all', 'current']:
            if target_platform in platforms_config:
                platforms_to_iterate = {target_platform: platforms_config[target_platform]}
            else:
                print(f"❌ Plataforma '{target_platform}' não definida no arquivo de configuração.")
                return False
        elif target_platform == 'current':
            if current_os_platform and current_os_platform in platforms_config:
                 platforms_to_iterate = {current_os_platform: platforms_config[current_os_platform]}
            else:
                print(f"❌ Plataforma atual '{current_os_platform}' não está habilitada ou definida no arquivo de configuração.")
                return False
        else: # 'all'
            platforms_to_iterate = platforms_config
        
        for platform, settings in platforms_to_iterate.items():
            if not self._get_config_value(['platforms', platform, 'enabled'], default=False):
                print(f"\n⏭️  {platform}: desabilitado na configuração")
                continue
            
            print(f"\n{'='*60}")
            print(f"🎯 Compilando para: {platform.upper()}")
            print(f"{ '='*60}")
            
            success = False
            # Trata o empacotamento Flatpak separadamente
            if platform == 'linux' and self._get_config_value(['platforms', platform, 'packaging']) == 'flatpak':
                success = self.build_flatpak(platform)
                if success:
                    self.organize_release(platform)
            elif builder == 'pyinstaller':
                if platform == 'windows' and os.name != 'nt':
                    success = self.build_pyinstaller_wine(platform)
                else:
                    success = self.build_pyinstaller(platform)
                
                if success:
                    self.organize_release(platform)

            elif builder == 'nuitka':
                # Lógica similar para Nuitka, se necessário
                success = self.build_nuitka(platform)
                if success:
                    self.organize_release(platform)
            else:
                print(f"❌ Builder desconhecido: {builder}")
            
            if success:
                success_count += 1
        
        print(f"\n{'='*60}")
        print(f"✅ Compilação concluída: {success_count} plataforma(s) construída(s) com sucesso")
        print(f"{ '='*60}")
        print(f"\n📁 Arquivos em: {self.builder_dir / 'release'}")
        
        return success_count > 0

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Universal Python Cross-Compiler')
    parser.add_argument('--config', default='build_config.json', help='Arquivo de configuração')
    parser.add_argument('--builder', choices=['pyinstaller', 'nuitka'], default='pyinstaller',
                       help='Ferramenta de build')
    parser.add_argument('--clean', action='store_true', help='Limpar arquivos de build')
    parser.add_argument('--platform', choices=['all', 'current', 'windows', 'linux', 'macos'],
                       default='all', help='Plataforma alvo (padrão: all)')
    
    args = parser.parse_args()
    
    builder = CrossBuilder(args.config)
    
    if args.clean:
        builder.clean()
    else:
        success = builder.build_all(args.builder, target_platform=args.platform)
        sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()
