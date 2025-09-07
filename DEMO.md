# 🎮 Demo Rápido - Simulado ENADE

## ⚡ Teste Imediato

### 1. **Executar o App**
```bash
streamlit run app.py
```

### 2. **Primeira Impressão**
Ao abrir, você verá:
- 📚 **Header profissional** com título e descrição
- ⏱️ **Cronômetro regressivo** (4:00:00) em verde
- 📊 **Sidebar** com estatísticas e controles
- 🎯 **Questão 01** - Formação Geral (cor vermelha)

### 3. **Teste as Funcionalidades Principais**

#### **Navegação**
- ✅ Use os botões **Anterior/Próxima**
- ✅ Teste o **filtro "Apenas não respondidas"** na sidebar
- ✅ Selecione uma questão diretamente no dropdown "Ir para questão"

#### **Respostas**
- ✅ Selecione uma alternativa (A-E) com os radio buttons
- ✅ Adicione uma **observação** no campo de texto
- ✅ Veja o **indicador ✓** aparecer na sidebar

#### **Categorias**
- ✅ Navegue para questão 9+ para ver **Conhecimento Específico** (cor azul-verde)
- ✅ Use o **filtro por categoria** na sidebar
- ✅ Observe as **estatísticas por categoria**

#### **Conteúdo Especial**
- ✅ **Questão 02**: Tem itens romanos (I, II, III)
- ✅ **Questão 03**: Tem tabela de dados
- ✅ **Questão 16**: Tem legenda de imagem
- ✅ Veja os **ícones de conteúdo** (📝 📊 🖼️)

#### **Cronômetro**
- ✅ Observe a **cor do cronômetro** (verde → laranja → vermelho)
- ✅ Veja **tempo decorrido/restante** na sidebar
- ✅ Toggle **"Mostrar cronômetro"** para ocultar

#### **Exportação**
- ✅ Responda algumas questões
- ✅ Clique **"📥 JSON"** na sidebar para baixar backup
- ✅ Clique **"📥 CSV"** para relatório completo

#### **Resumo Final**
- ✅ Clique **"🏁 Finalizar"** 
- ✅ Veja **dashboard com métricas**
- ✅ Analise **desempenho por categoria**
- ✅ Explore **tabela detalhada** com filtros

## 🔍 Pontos de Destaque

### **Visual**
- **Cores categorizadas**: Vermelho (Formação Geral) vs Azul-verde (Conhecimento Específico)
- **Cronômetro dinâmico**: Muda cor conforme tempo restante
- **Indicadores claros**: ✓ respondida, ○ não respondida
- **Layout responsivo**: Funciona bem em diferentes tamanhos

### **Funcional**
- **32 questões** carregadas automaticamente
- **Detecção inteligente** de conteúdo (itens, tabelas, imagens)
- **Persistência** automática de respostas
- **Navegação flexível** com filtros avançados

### **Dados**
- **Questões 1-8**: Formação Geral (8 questões)
- **Questões 9-32**: Conhecimento Específico (24 questões)
- **Metadados**: 11 com itens romanos, 4 com tabelas, 4 com imagens

## ⏱️ Teste Cronômetro (Opcional)

Para testar o cronômetro rapidamente:

1. **Edite temporariamente** o `app.py`:
```python
# Linha 18: Mude de 4 horas para 1 minuto
DEFAULT_TIME_LIMIT = 60  # 1 minuto para teste
```

2. **Execute** e veja o cronômetro em ação
3. **Restaure** o valor original depois: `4 * 60 * 60`

## 📱 Teste Mobile

- **Abra** em tablet/celular
- **Sidebar** se torna colapsível
- **Layout** se adapta automaticamente
- **Touch** funciona normalmente

## 🎯 Cenários de Uso

### **Estudante**
1. Inicia simulado com cronômetro
2. Responde questões com anotações
3. Usa filtros para revisar não respondidas
4. Exporta backup (JSON) periodicamente
5. Finaliza com resumo completo

### **Professor**
1. Configura simulado para turma
2. Estudantes fazem backup das respostas
3. Professor coleta arquivos JSON
4. Analisa relatórios CSV exportados
5. Identifica padrões por categoria

## 🚀 Próximos Passos

Após o teste:
1. **Customize** as cores/configurações se desejar
2. **Documente** processo para sua instituição
3. **Treine** usuários com este demo
4. **Colete** feedback para melhorias

---

**Tempo estimado do demo: 10-15 minutos** ⏱️
