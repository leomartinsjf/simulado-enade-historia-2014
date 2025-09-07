# 📚 Simulado ENADE História 2014 — Streamlit

Sistema interativo completo de simulado ENADE com cronômetro, estatísticas avançadas e interface profissional.

## ✨ Principais Funcionalidades

### 🎯 **Simulado Realista**
- **Cronômetro regressivo** com 4 horas de duração
- **Categorização automática**: Formação Geral (Q1-8) vs Conhecimento Específico (Q9-32)
- **Interface profissional** com cores categorizadas e design responsivo
- **Navegação flexível** com filtros avançados

### 📊 **Análise e Progresso**
- **Estatísticas em tempo real** por categoria
- **Progresso visual** com barras e percentuais
- **Metadados automáticos**: detecta questões com itens romanos, tabelas e imagens
- **Resumo final abrangente** com dashboard completo

### 💾 **Persistência e Backup**
- **Importação/Exportação JSON** para backup das respostas
- **Relatórios CSV detalhados** com todas as informações
- **Observações pessoais** para cada questão
- **Recuperação de sessão** automática

## 🚀 Instalação e Uso

### Pré-requisitos
- Python 3.10+
- Streamlit 1.36+
- Pandas 2.2+

### Instalação Rápida
```bash
# Clone ou baixe os arquivos
cd /caminho/para/SIMULADO

# Instale as dependências
pip install -r requirements.txt

# Execute o aplicativo
streamlit run app.py
```

### Estrutura de Arquivos
```
SIMULADO/
├── app.py                          # Aplicação principal
├── requirements.txt                # Dependências
├── README.md                      # Este arquivo
├── MELHORIAS.md                   # Documentação detalhada
└── llama-extract-*-historia*.json # Arquivo de questões (detectado automaticamente)
```

## 🎮 Como Usar

### 1. **Iniciar Simulado**
- Execute `streamlit run app.py`
- O app detecta automaticamente o arquivo JSON de questões
- Cronômetro inicia automaticamente (4 horas)

### 2. **Navegação**
- **Sidebar**: Controles completos de navegação e filtros
- **Filtros**: Por categoria, apenas não respondidas
- **Navegação direta**: Selecione qualquer questão
- **Botões**: Anterior/Próxima, Limpar, Finalizar

### 3. **Respondendo Questões**
- **Radio buttons** para seleção de alternativas (A-E)
- **Campo de observações** para anotações pessoais
- **Salvamento automático** das respostas
- **Indicadores visuais**: ✓ respondida, ○ não respondida

### 4. **Monitoramento**
- **Cronômetro visual**: Verde → Laranja → Vermelho
- **Progresso por categoria** na sidebar
- **Estatísticas em tempo real**
- **Tempo decorrido/restante**

### 5. **Finalização**
- **Resumo completo** com análise por categoria
- **Tabela detalhada** de todas as respostas
- **Exportação** em JSON (backup) ou CSV (relatório)
- **Opções**: Continuar, Reiniciar ou Exportar

## 📋 Funcionalidades Detalhadas

### **Interface Aprimorada**
- Design moderno com cores categorizadas
- Layout responsivo para desktop e mobile  
- Ícones e emojis para melhor UX
- CSS personalizado para estilização

### **Sistema de Tempo**
- Cronômetro regressivo configurável
- Alertas visuais por tempo restante
- Finalização automática no tempo limite
- Controle para mostrar/ocultar

### **Análise de Conteúdo**
- **Detecção automática** de:
  - 📝 Itens romanos (I, II, III, IV, V)
  - 📊 Tabelas em markdown ou chave-valor
  - 🖼️ Legendas de imagem
- **Parser inteligente** para diferentes formatos
- **Metadados** organizados por questão

### **Navegação Avançada**
- Filtro por categoria (Todas/Formação Geral/Conhecimento Específico)
- Filtro "Apenas não respondidas"
- Seleção direta de qualquer questão
- Indicadores visuais de status

### **Importação/Exportação**
- **JSON**: Backup completo das respostas
- **CSV**: Relatório detalhado com:
  - Número e categoria da questão
  - Resposta selecionada e texto
  - Indicadores de conteúdo
  - Observações pessoais
- **Validação** na importação
- **Timestamps** automáticos nos arquivos

## 🔧 Estrutura Técnica

### **Organização do Código**
```python
# Configurações e constantes
QUESTION_CATEGORIES = {...}
DEFAULT_TIME_LIMIT = 4 * 60 * 60

# Seções principais:
├── Data Loading and Processing    # Carregamento e análise do JSON
├── Session State Management       # Gerenciamento de estado
├── Statistics and Analysis        # Cálculos e métricas
├── UI Components                  # Componentes da interface
└── Main Application              # Aplicação principal
```

### **Dados Suportados**
O sistema processa automaticamente:
- Texto das questões e alternativas A-E
- Itens romanos numerados
- Tabelas em formato markdown
- Dados estruturados chave-valor
- Legendas e referências de imagem
- Metadados dos blocos do JSON

### **Performance**
- **Caching** com `@st.cache_data` para carregamento
- **Lazy loading** de componentes pesados
- **State management** otimizado
- **Error handling** robusto

## 📊 Formato do JSON

Estrutura esperada (exemplo):
```json
[
  {
    "2014_enade_historia_licenciatura": null,
    "questions": [
      {
        "question_number": "01",
        "question_text": "Texto da questão...",
        "roman_numerals": ["I. Item 1", "II. Item 2", "III. Item 3"],
        "options": {
          "A": "Alternativa A",
          "B": "Alternativa B", 
          "C": "Alternativa C",
          "D": "Alternativa D",
          "E": "Alternativa E"
        },
        "image_caption": "Legenda da imagem...",
        "table_data": "Dados tabulares..."
      }
    ]
  }
]
```

## 🎨 Personalização

### **Cores por Categoria**
- **Formação Geral**: `#FF6B6B` (Vermelho)
- **Conhecimento Específico**: `#4ECDC4` (Azul-verde)

### **Configurações**
```python
# Tempo padrão (4 horas)
DEFAULT_TIME_LIMIT = 4 * 60 * 60

# Categorias das questões
QUESTION_CATEGORIES = {
    "formacao_geral": {"range": (1, 8), "name": "Formação Geral", "color": "#FF6B6B"},
    "conhecimento_especifico": {"range": (9, 32), "name": "Conhecimento Específico", "color": "#4ECDC4"},
}
```

## 🐛 Solução de Problemas

### **Arquivo não encontrado**
- Certifique-se de que o arquivo JSON está na mesma pasta do `app.py`
- O app prioriza arquivos com "2014_historia_licenciatura" no nome

### **Erro na importação**
- Verifique se o arquivo JSON de respostas tem formato válido: `{"0": "A", "1": "B", ...}`
- IDs devem ser números (string) e respostas letras A-E

### **Performance lenta**
- Arquivos JSON muito grandes podem demorar para carregar
- Use o cache do Streamlit (já implementado)

## 📝 Changelog

### Versão Atual (Aprimorada)
- ✅ Interface profissional com cores categorizadas
- ✅ Sistema de cronômetro com alertas visuais
- ✅ Estatísticas avançadas por categoria
- ✅ Navegação e filtros aprimorados
- ✅ Parser melhorado para tabelas
- ✅ Importação/exportação robusta
- ✅ Resumo final abrangente
- ✅ Tratamento de erros completo
- ✅ Documentação detalhada

### Versão Original
- ✅ Carregamento básico de questões
- ✅ Navegação simples
- ✅ Respostas por selectbox
- ✅ Exportação básica JSON/CSV

## 📞 Suporte

Para questões ou problemas:
1. Verifique a documentação em `MELHORIAS.md`
2. Confirme que os arquivos estão na estrutura correta
3. Teste com arquivo JSON menor se houver problemas de performance

---

**Desenvolvido para facilitar a preparação para o ENADE com uma experiência de simulado profissional e completa.** 🎓


