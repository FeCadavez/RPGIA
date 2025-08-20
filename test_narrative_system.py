#!/usr/bin/env python3
"""
Teste do Sistema Narrativo RPGIA
Demonstra as capacidades do sistema de narrativas
"""

import sys
from pathlib import Path

# Adicionar o diretório src ao path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from narrative import NarrativeIntegrator, create_narrative_response, get_narrative_suggestions


def test_narrative_system():
    """Testa o sistema narrativo"""
    print("🎭 TESTE DO SISTEMA NARRATIVO RPGIA")
    print("=" * 50)
    
    # Inicializar integrador
    integrator = NarrativeIntegrator()
    
    # Mostrar estatísticas
    stats = integrator.get_narrative_statistics()
    print(f"\n📊 Estatísticas do Dataset:")
    print(f"   - Total de exemplos: {stats['total_examples']}")
    print(f"   - Dados de treinamento: {stats['training_data_count']}")
    
    print(f"\n📈 Distribuição por Tipo:")
    for tipo, count in stats['type_distribution'].items():
        print(f"   - {tipo}: {count}")
    
    # Testar geração de respostas
    print(f"\n🎯 Testando Geração de Respostas:")
    
    test_actions = [
        "entrar na taverna",
        "explorar as ruínas",
        "atacar o dragão",
        "curar o ferido",
        "negociar com o mercador",
        "investigar o laboratório",
        "meditar no templo",
        "forjar uma espada"
    ]
    
    for action in test_actions:
        print(f"\n🔹 Ação: '{action}'")
        response = create_narrative_response(action)
        print(f"   Resposta: {response[:100]}...")
        
        # Mostrar sugestões
        suggestions = get_narrative_suggestions(action)
        if suggestions:
            print(f"   Sugestões: {', '.join(suggestions[:3])}")
    
    # Testar busca por palavra-chave
    print(f"\n🔍 Testando Busca por Palavra-chave:")
    search_results = integrator.search_narratives("dragão")
    print(f"   Encontradas {len(search_results)} narrativas com 'dragão'")
    
    for i, result in enumerate(search_results[:3]):
        print(f"   {i+1}. {result['contexto'][:60]}...")
    
    # Testar narrativas por clima
    print(f"\n🌤️ Testando Narrativas por Clima:")
    mysterious_narratives = integrator.get_narratives_by_climate("misterioso")
    print(f"   Encontradas {len(mysterious_narratives)} narrativas misteriosas")
    
    # Testar narrativas por local
    print(f"\n🏰 Testando Narrativas por Local:")
    tavern_narratives = integrator.get_narratives_by_location("taverna")
    print(f"   Encontradas {len(tavern_narratives)} narrativas de taverna")
    
    # Testar narrativa aleatória
    print(f"\n🎲 Testando Narrativa Aleatória:")
    random_narrative = integrator.get_random_narrative()
    if random_narrative:
        print(f"   Contexto: {random_narrative['contexto']}")
        print(f"   Ação: {random_narrative['entrada_jogador']}")
        print(f"   Resposta: {random_narrative['resposta_IA'][:100]}...")
    
    print(f"\n✅ Teste do Sistema Narrativo Concluído!")


def interactive_test():
    """Teste interativo do sistema narrativo"""
    print("\n🎮 TESTE INTERATIVO")
    print("=" * 30)
    print("Digite ações e veja as respostas narrativas!")
    print("Digite 'sair' para encerrar.")
    
    integrator = NarrativeIntegrator()
    
    while True:
        try:
            action = input("\n🎯 Sua ação: ").strip()
            
            if action.lower() in ['sair', 'exit', 'quit']:
                break
            
            if not action:
                continue
            
            # Gerar resposta
            response = create_narrative_response(action)
            print(f"📖 Narrativa: {response}")
            
            # Mostrar sugestões
            suggestions = get_narrative_suggestions(action)
            if suggestions:
                print(f"💡 Sugestões: {', '.join(suggestions[:3])}")
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"❌ Erro: {e}")
    
    print("\n👋 Teste interativo encerrado!")


def main():
    """Função principal"""
    print("🚀 Iniciando Testes do Sistema Narrativo RPGIA")
    
    # Teste básico
    test_narrative_system()
    
    # Perguntar se quer teste interativo
    try:
        choice = input("\n🎮 Deseja fazer o teste interativo? (s/n): ").strip().lower()
        if choice in ['s', 'sim', 'y', 'yes']:
            interactive_test()
    except KeyboardInterrupt:
        pass
    
    print("\n🎉 Todos os testes concluídos!")


if __name__ == "__main__":
    main()
