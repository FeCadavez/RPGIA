# 🔧 Solução para Problemas de Instalação no Windows

## Problema Identificado
O erro de instalação ocorre porque algumas dependências (pandas, numpy) precisam ser compiladas e você não tem um compilador C instalado no Windows.

## Soluções Disponíveis

### Opção 1: Instalação Simplificada (Recomendada)
Execute o script de instalação simplificado:

```powershell
.\install_simple.bat
```

Este script instala as dependências em etapas, evitando os pacotes problemáticos.

### Opção 2: Instalação Manual por Etapas

1. **Atualize o pip primeiro:**
```powershell
python -m pip install --upgrade pip
```

2. **Instale as dependências básicas:**
```powershell
pip install python-dotenv==1.0.0
pip install requests==2.31.0
pip install pydantic==2.5.0
pip install click==8.1.7
```

3. **Instale as dependências de logging:**
```powershell
pip install loguru==0.7.2
pip install rich==13.7.0
```

4. **Instale as dependências de banco:**
```powershell
pip install psycopg2-binary==2.9.7
pip install sqlalchemy==2.0.23
```

5. **Instale as dependências de desenvolvimento:**
```powershell
pip install pytest==7.4.3
pip install pytest-cov==4.1.0
pip install black==23.11.0
pip install flake8==6.1.0
pip install mypy==1.7.1
```

6. **Instale as dependências alternativas:**
```powershell
pip install tabulate==0.9.0
pip install openpyxl==3.1.2
pip install xlrd==2.0.1
```

### Opção 3: Instalar Compilador C (Para pandas completo)

Se você quiser usar pandas, instale o Visual Studio Build Tools:

1. Baixe o Visual Studio Build Tools: https://visualstudio.microsoft.com/downloads/#build-tools-for-visual-studio-2022
2. Instale apenas as "C++ build tools"
3. Depois execute: `pip install pandas==2.1.4`

## Verificação da Instalação

Após a instalação, teste se tudo está funcionando:

```powershell
python src/main.py
```

## Próximos Passos

1. **Configure o arquivo de ambiente:**
```powershell
copy config.env.example config.env
# Edite o arquivo config.env com suas configurações
```

2. **Instale o PostgreSQL** (se ainda não tiver):
   - Baixe de: https://postgresql.org/download/windows/
   - Instale com as configurações padrão

3. **Crie o banco de dados:**
```powershell
psql -U postgres -f database/init.sql
```

4. **Teste o sistema:**
```powershell
python src/main.py
```

## Notas Importantes

- O sistema funciona perfeitamente sem pandas
- Usamos `tabulate` como alternativa para exibição de tabelas
- Todas as funcionalidades principais estão disponíveis
- Se precisar de pandas no futuro, pode instalá-lo separadamente

## Suporte

Se ainda tiver problemas, tente:
1. Usar um ambiente virtual: `python -m venv venv && venv\Scripts\activate`
2. Instalar apenas as dependências essenciais primeiro
3. Verificar se o Python está no PATH do sistema

