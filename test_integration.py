#!/usr/bin/env python3
"""
Teste de Integração Completo do RPGIA
Executa todo o código e registra erros para correção
"""
import sys
import os
import traceback
import logging
from pathlib import Path
from datetime import datetime
import subprocess
import time

# Adicionar o diretório src ao Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Configurar logging
def setup_logging():
    """Configura o sistema de logging para capturar todos os erros"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"integration_test_{timestamp}.log"
    
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    return log_file

def test_module_imports():
    """Testa importação de todos os módulos"""
    logger = logging.getLogger("test_imports")
    errors = []
    
    modules_to_test = [
        "character",
        "character.manager", 
        "character.models",
        "aurora",
        "aurora.integrator",
        "aurora.models",
        "ui",
        "ui.main_app",
        "ui.screens",
        "ui.widgets"
    ]
    
    logger.info("=== TESTANDO IMPORTAÇÕES DE MÓDULOS ===")
    
    for module_name in modules_to_test:
        try:
            logger.info(f"Testando importação: {module_name}")
            __import__(module_name)
            logger.info(f"✅ {module_name} - OK")
        except Exception as e:
            error_msg = f"❌ {module_name} - ERRO: {str(e)}"
            logger.error(error_msg)
            errors.append((module_name, str(e), traceback.format_exc()))
    
    return errors

def test_character_system():
    """Testa o sistema de personagens"""
    logger = logging.getLogger("test_characters")
    errors = []
    
    logger.info("=== TESTANDO SISTEMA DE PERSONAGENS ===")
    
    try:
        from character import CharacterManager, Character
        from character.models import CharacterStats, CharacterCombat, CharacterInfo
        
        # Testar criação de personagem
        logger.info("Testando criação de personagem...")
        char_manager = CharacterManager("data")
        
        # Testar carregamento de personagens
        logger.info("Testando carregamento de personagens...")
        characters = char_manager.get_all_characters()
        logger.info(f"✅ Carregados {len(characters)} personagens")
        
        # Testar personagem específico
        if characters:
            char = characters[0]
            logger.info(f"✅ Personagem testado: {char.info.name}")
            
            # Testar atributos
            logger.info(f"  - HP: {char.combat.current_hp}/{char.combat.max_hp}")
            logger.info(f"  - Mana: {char.combat.current_mana}/{char.combat.max_mana}")
            logger.info(f"  - AC: {char.combat.armor_class}")
            
    except Exception as e:
        error_msg = f"❌ Sistema de personagens - ERRO: {str(e)}"
        logger.error(error_msg)
        errors.append(("character_system", str(e), traceback.format_exc()))
    
    return errors

def test_aurora_integration():
    """Testa a integração com Aurora Builder"""
    logger = logging.getLogger("test_aurora")
    errors = []
    
    logger.info("=== TESTANDO INTEGRAÇÃO AURORA BUILDER ===")
    
    try:
        from aurora import AuroraIntegrator
        
        # Testar integrador
        logger.info("Testando integrador Aurora...")
        integrator = AuroraIntegrator("Aurora")
        
        # Testar carregamento de dados
        logger.info("Testando carregamento de dados Aurora...")
        characters = integrator.parser.parse_all_characters()
        
        logger.info(f"✅ Personagens Aurora carregados: {len(characters)}")
        
        # Testar sincronização
        logger.info("Testando sincronização...")
        sync_stats = integrator.sync_aurora_characters()
        logger.info(f"✅ Sincronização concluída: {sync_stats}")
        
    except Exception as e:
        error_msg = f"❌ Integração Aurora - ERRO: {str(e)}"
        logger.error(error_msg)
        errors.append(("aurora_integration", str(e), traceback.format_exc()))
    
    return errors

def test_ui_components():
    """Testa os componentes da UI"""
    logger = logging.getLogger("test_ui")
    errors = []
    
    logger.info("=== TESTANDO COMPONENTES DA UI ===")
    
    try:
        from ui.widgets import CharacterPanel, InventoryPanel, ChatPanel, CombatPanel
        from ui.screens import MainScreen, CombatScreen, InventoryScreen
        from ui.main_app import RPGIAApp
        
        logger.info("✅ Todos os widgets importados com sucesso")
        logger.info("✅ Todas as telas importadas com sucesso")
        logger.info("✅ Aplicação principal importada com sucesso")
        
        # Testar criação de widgets (sem renderizar)
        logger.info("Testando criação de widgets...")
        
        # CharacterPanel
        try:
            char_panel = CharacterPanel()
            logger.info("✅ CharacterPanel criado com sucesso")
        except Exception as e:
            errors.append(("CharacterPanel", str(e), traceback.format_exc()))
        
        # InventoryPanel
        try:
            inv_panel = InventoryPanel()
            logger.info("✅ InventoryPanel criado com sucesso")
        except Exception as e:
            errors.append(("InventoryPanel", str(e), traceback.format_exc()))
        
        # ChatPanel
        try:
            chat_panel = ChatPanel()
            logger.info("✅ ChatPanel criado com sucesso")
        except Exception as e:
            errors.append(("ChatPanel", str(e), traceback.format_exc()))
        
        # CombatPanel
        try:
            combat_panel = CombatPanel()
            logger.info("✅ CombatPanel criado com sucesso")
        except Exception as e:
            errors.append(("CombatPanel", str(e), traceback.format_exc()))
        
    except Exception as e:
        error_msg = f"❌ Componentes UI - ERRO: {str(e)}"
        logger.error(error_msg)
        errors.append(("ui_components", str(e), traceback.format_exc()))
    
    return errors

def test_css_file():
    """Testa o arquivo CSS"""
    logger = logging.getLogger("test_css")
    errors = []
    
    logger.info("=== TESTANDO ARQUIVO CSS ===")
    
    try:
        css_file = Path("rpgia.css")
        if not css_file.exists():
            errors.append(("css_file", "Arquivo rpgia.css não encontrado", ""))
            logger.error("❌ Arquivo rpgia.css não encontrado")
        else:
            logger.info("✅ Arquivo rpgia.css encontrado")
            
            # Testar sintaxe básica
            with open(css_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Verificar variáveis CSS não suportadas
            if '$' in content:
                logger.warning("⚠️ Arquivo CSS contém variáveis ($) que podem não ser suportadas")
            
            # Verificar @media queries
            if '@media' in content:
                logger.warning("⚠️ Arquivo CSS contém @media queries que podem não ser suportadas")
            
            # Verificar @keyframes
            if '@keyframes' in content:
                logger.warning("⚠️ Arquivo CSS contém @keyframes que podem não ser suportadas")
                
            logger.info("✅ Arquivo CSS lido com sucesso")
            
    except Exception as e:
        error_msg = f"❌ Arquivo CSS - ERRO: {str(e)}"
        logger.error(error_msg)
        errors.append(("css_file", str(e), traceback.format_exc()))
    
    return errors

def test_file_structure():
    """Testa a estrutura de arquivos"""
    logger = logging.getLogger("test_structure")
    errors = []
    
    logger.info("=== TESTANDO ESTRUTURA DE ARQUIVOS ===")
    
    required_files = [
        "src/__init__.py",
        "src/character/__init__.py",
        "src/character/manager.py",
        "src/character/models.py",
        "src/aurora/__init__.py",
        "src/aurora/integrator.py",
        "src/aurora/models.py",
        "src/ui/__init__.py",
        "src/ui/main_app.py",
        "src/ui/screens.py",
        "src/ui/widgets.py",
        "rpgia.css",
        "run_ui.py",
        "requirements.txt"
    ]
    
    for file_path in required_files:
        if Path(file_path).exists():
            logger.info(f"✅ {file_path}")
        else:
            logger.error(f"❌ {file_path} - NÃO ENCONTRADO")
            errors.append(("file_structure", f"Arquivo {file_path} não encontrado", ""))
    
    return errors

def test_dependencies():
    """Testa as dependências Python"""
    logger = logging.getLogger("test_dependencies")
    errors = []
    
    logger.info("=== TESTANDO DEPENDÊNCIAS ===")
    
    required_packages = [
        "textual",
        "rich",
        "click",
        "loguru",
        "tabulate"
    ]
    
    for package in required_packages:
        try:
            __import__(package)
            logger.info(f"✅ {package}")
        except ImportError:
            logger.error(f"❌ {package} - NÃO INSTALADO")
            errors.append(("dependencies", f"Pacote {package} não instalado", ""))
    
    return errors

def run_ui_test():
    """Testa a execução da UI (sem interface gráfica)"""
    logger = logging.getLogger("test_ui_execution")
    errors = []
    
    logger.info("=== TESTANDO EXECUÇÃO DA UI ===")
    
    try:
        # Testar importação da aplicação principal
        from ui.main_app import RPGIAApp, run_rpgia_ui
        
        logger.info("✅ Aplicação principal importada")
        
        # Testar criação da aplicação (sem executar)
        app = RPGIAApp()
        logger.info("✅ Aplicação criada com sucesso")
        
        # Verificar propriedades da aplicação
        logger.info(f"  - Título: {app.TITLE}")
        logger.info(f"  - CSS Path: {app.CSS_PATH}")
        
        # Verificar se o arquivo CSS existe
        css_path = Path(app.CSS_PATH)
        if css_path.exists():
            logger.info("✅ Arquivo CSS encontrado")
        else:
            logger.error("❌ Arquivo CSS não encontrado")
            errors.append(("ui_css", f"Arquivo CSS não encontrado: {app.CSS_PATH}", ""))
        
    except Exception as e:
        error_msg = f"❌ Execução UI - ERRO: {str(e)}"
        logger.error(error_msg)
        errors.append(("ui_execution", str(e), traceback.format_exc()))
    
    return errors

def main():
    """Função principal do teste de integração"""
    print("🚀 INICIANDO TESTE DE INTEGRAÇÃO COMPLETO DO RPGIA")
    print("=" * 60)
    
    # Configurar logging
    log_file = setup_logging()
    logger = logging.getLogger("main")
    
    logger.info("Iniciando teste de integração completo")
    
    all_errors = []
    
    # Executar todos os testes
    tests = [
        ("Estrutura de Arquivos", test_file_structure),
        ("Dependências", test_dependencies),
        ("Importações de Módulos", test_module_imports),
        ("Sistema de Personagens", test_character_system),
        ("Integração Aurora", test_aurora_integration),
        ("Arquivo CSS", test_css_file),
        ("Componentes UI", test_ui_components),
        ("Execução UI", run_ui_test)
    ]
    
    for test_name, test_func in tests:
        logger.info(f"\n{'='*20} {test_name} {'='*20}")
        try:
            errors = test_func()
            all_errors.extend(errors)
        except Exception as e:
            logger.error(f"❌ Teste {test_name} falhou: {str(e)}")
            all_errors.append((test_name, str(e), traceback.format_exc()))
    
    # Relatório final
    logger.info(f"\n{'='*60}")
    logger.info("RELATÓRIO FINAL")
    logger.info(f"{'='*60}")
    
    if all_errors:
        logger.error(f"❌ ENCONTRADOS {len(all_errors)} ERROS:")
        for i, (component, error, traceback_text) in enumerate(all_errors, 1):
            logger.error(f"\n{i}. {component}:")
            logger.error(f"   Erro: {error}")
            if traceback_text:
                logger.error(f"   Traceback: {traceback_text}")
    else:
        logger.info("✅ TODOS OS TESTES PASSARAM! Sistema pronto para uso.")
    
    logger.info(f"\nLog completo salvo em: {log_file}")
    
    # Salvar resumo dos erros em arquivo separado
    error_summary_file = Path("logs") / f"error_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(error_summary_file, 'w', encoding='utf-8') as f:
        f.write("RESUMO DE ERROS - RPGIA INTEGRATION TEST\n")
        f.write("=" * 50 + "\n\n")
        
        if all_errors:
            f.write(f"Total de erros encontrados: {len(all_errors)}\n\n")
            for i, (component, error, traceback_text) in enumerate(all_errors, 1):
                f.write(f"{i}. {component}\n")
                f.write(f"   Erro: {error}\n")
                if traceback_text:
                    f.write(f"   Traceback:\n{traceback_text}\n")
                f.write("-" * 40 + "\n")
        else:
            f.write("✅ NENHUM ERRO ENCONTRADO!\n")
    
    print(f"\n📋 Resumo de erros salvo em: {error_summary_file}")
    print(f"📄 Log completo salvo em: {log_file}")
    
    return all_errors

if __name__ == "__main__":
    main()
