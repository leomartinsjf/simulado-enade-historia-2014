import io
import json
import os
import glob
import time
from datetime import datetime, timedelta
from typing import Any, Dict, List, Tuple, Optional

import pandas as pd
import streamlit as st


# ============================================================================
# Configuration and Constants
# ============================================================================

QUESTION_CATEGORIES = {
    "formacao_geral": {"range": (1, 8), "name": "Formação Geral", "color": "#FF6B6B"},
    "conhecimento_especifico": {"range": (9, 32), "name": "Conhecimento Específico", "color": "#4ECDC4"},
}

DEFAULT_TIME_LIMIT = 4 * 60 * 60  # 4 hours in seconds


# ============================================================================
# Data Loading and Processing
# ============================================================================

def _find_exam_file() -> str:
    """Find the exam JSON file with improved error handling."""
    try:
        json_files = sorted(glob.glob("*.json"))
        # Priority: files containing the specific exam identifier
        for candidate in json_files:
            if "2014_historia_licenciatura" in candidate:
                return candidate
        # Fallback: any JSON file
        if json_files:
            return json_files[0]
    except Exception as e:
        st.error(f"Erro ao buscar arquivos JSON: {e}")
    return ""


@st.cache_data(show_spinner=False)
def load_questions() -> Tuple[str, List[Dict[str, Any]], Dict[str, Any]]:
    """Load and normalize questions with metadata extraction."""
    path = _find_exam_file()
    if not path or not os.path.exists(path):
        return path, [], {}

    try:
        with open(path, "r", encoding="utf-8") as f:
            raw = json.load(f)
    except Exception as e:
        st.error(f"Erro ao carregar JSON: {e}")
        return path, [], {}

    # Flatten questions from all blocks
    flat: List[Dict[str, Any]] = []
    metadata = {"total_blocks": len(raw), "file_size": os.path.getsize(path)}
    
    for block_idx, block in enumerate(raw):
        questions_in_block = block.get("questions", []) or []
        for q in questions_in_block:
            q["_block_index"] = block_idx
            flat.append(q)

    # Process and enrich each question
    letters = ["A", "B", "C", "D", "E"]
    for idx, q in enumerate(flat):
        # Process options
        opts_obj: Dict[str, str] = q.get("options") or {}
        opts_list = []
        for lt in letters:
            txt = opts_obj.get(lt)
            if isinstance(txt, str):
                txt = txt.strip()
            if txt:  # Include even empty options for consistency
                opts_list.append((lt, txt))

        # Add metadata
        q["_options_list"] = opts_list
        q["_qid"] = idx
        q["_display_number"] = q.get("question_number") or f"{idx + 1:02d}"
        q["_category"] = _determine_question_category(idx + 1)
        q["_has_roman_numerals"] = bool(q.get("roman_numerals"))
        q["_has_table"] = bool(q.get("table_data"))
        q["_has_image"] = bool(q.get("image_caption"))
        q["_text_length"] = len(q.get("question_text", ""))

    metadata.update({
        "total_questions": len(flat),
        "questions_with_romans": sum(1 for q in flat if q["_has_roman_numerals"]),
        "questions_with_tables": sum(1 for q in flat if q["_has_table"]),
        "questions_with_images": sum(1 for q in flat if q["_has_image"]),
    })

    return path, flat, metadata


def _determine_question_category(question_num: int) -> str:
    """Determine question category based on number."""
    try:
        # Ensure question_num is an integer
        if isinstance(question_num, str):
            question_num = int(question_num)
        
        for cat_id, cat_info in QUESTION_CATEGORIES.items():
            start, end = cat_info["range"]
            if isinstance(start, int) and isinstance(end, int) and start <= question_num <= end:
                return cat_id
    except (ValueError, TypeError):
        pass
    return "unknown"


def _parse_table_data(raw: Any) -> Optional[pd.DataFrame]:
    """Enhanced table parsing with better error handling."""
    if not raw:
        return None

    if not isinstance(raw, str):
        return None
        
    txt = raw.strip()
    if not txt:
        return None

    # Try markdown-style table parsing
    if "|" in txt and "\n" in txt:
        try:
            lines = [line.strip() for line in txt.splitlines() if line.strip()]
            if len(lines) < 2:
                return None
                
            # Process header and data rows
            processed_lines = []
            for line in lines:
                if line.startswith("|") and line.endswith("|"):
                    line = line[1:-1]  # Remove outer pipes
                cells = [cell.strip() for cell in line.split("|")]
                if cells and not all(cell == "" or "-" in cell for cell in cells):
                    processed_lines.append("\t".join(cells))
            
            if len(processed_lines) >= 2:
                buf = io.StringIO("\n".join(processed_lines))
                df = pd.read_table(buf, sep="\t", engine="python", header=0)
                if not df.empty:
                    return df
        except Exception:
            pass

    # Try key-value pair parsing
    try:
        rows: List[Dict[str, str]] = []
        all_keys: set[str] = set()
        
        for line in txt.splitlines():
            line = line.strip()
            if not line:
                continue
                
            # Handle comma-separated key:value pairs
            pairs = [p.strip() for p in line.split(",")]
            row: Dict[str, str] = {}
            
            for pair in pairs:
                if ":" in pair:
                    key, value = pair.split(":", 1)
                    key, value = key.strip(), value.strip()
                    if key and value:
                        row[key] = value
                        all_keys.add(key)
            
            if row:
                rows.append(row)
        
        if rows and all_keys:
            # Ensure all rows have all keys
            for row in rows:
                for key in all_keys:
                    row.setdefault(key, "")
            
            df = pd.DataFrame(rows)[list(all_keys)]
            if not df.empty:
                return df
                
    except Exception:
        pass

    return None


# ============================================================================
# Session State Management
# ============================================================================

def _initialize_session_state(total_questions: int) -> None:
    """Initialize session state with comprehensive defaults."""
    defaults = {
        "answers": {},
        "notes": {},
        "current_idx": 0,
        "show_summary": False,
        "start_time": time.time(),
        "time_limit": DEFAULT_TIME_LIMIT,
        "show_timer": True,
        "filter_category": "all",
        "show_only_unanswered": False,
        "last_activity": time.time(),
    }
    
    for key, default_value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default_value
    
    # Clamp current index
    if total_questions > 0:
        st.session_state["current_idx"] = max(0, min(st.session_state["current_idx"], total_questions - 1))


def _get_time_remaining() -> int:
    """Calculate remaining time in seconds."""
    elapsed = time.time() - st.session_state["start_time"]
    return max(0, st.session_state["time_limit"] - int(elapsed))


def _format_time(seconds: int) -> str:
    """Format seconds as HH:MM:SS."""
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


# ============================================================================
# Statistics and Analysis
# ============================================================================

def _calculate_statistics(questions: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calculate comprehensive statistics."""
    answered_ids = set(st.session_state["answers"].keys())
    total = len(questions)
    answered = len(answered_ids)
    
    # Category breakdown
    category_stats = {}
    for cat_id, cat_info in QUESTION_CATEGORIES.items():
        cat_questions = [q for q in questions if q["_category"] == cat_id]
        cat_answered = len([q for q in cat_questions if q["_qid"] in answered_ids])
        category_stats[cat_id] = {
            "name": cat_info["name"],
            "total": len(cat_questions),
            "answered": cat_answered,
            "percentage": (cat_answered / len(cat_questions) * 100) if cat_questions else 0,
            "color": cat_info["color"]
        }
    
    return {
        "total": total,
        "answered": answered,
        "remaining": total - answered,
        "percentage": (answered / total * 100) if total else 0,
        "answered_ids": answered_ids,
        "category_stats": category_stats,
        "time_elapsed": time.time() - st.session_state["start_time"],
        "time_remaining": _get_time_remaining(),
    }


# ============================================================================
# UI Components
# ============================================================================

def _render_timer() -> None:
    """Render countdown timer."""
    if not st.session_state.get("show_timer", True):
        return
        
    remaining = _get_time_remaining()
    if remaining <= 0:
        st.error("⏰ Tempo esgotado!")
        st.session_state["show_summary"] = True
        st.rerun()
    else:
        time_color = "red" if remaining < 1800 else "orange" if remaining < 3600 else "green"
        st.markdown(f"""
        <div style="text-align: center; padding: 10px; background-color: {time_color}20; border-radius: 5px; margin-bottom: 20px;">
            <h3 style="margin: 0; color: {time_color};">⏱️ {_format_time(remaining)}</h3>
        </div>
        """, unsafe_allow_html=True)


def _render_enhanced_sidebar(stats: Dict[str, Any], questions: List[Dict[str, Any]]) -> None:
    """Enhanced sidebar with comprehensive navigation and controls."""
    st.sidebar.markdown("## 📊 Progresso")
    
    # Overall progress
    st.sidebar.metric("Questões respondidas", f"{stats['answered']}/{stats['total']}", 
                     f"{stats['percentage']:.1f}%")
    st.sidebar.progress(stats['percentage'] / 100)
    
    # Category breakdown
    st.sidebar.markdown("### Por categoria")
    for cat_id, cat_stats in stats["category_stats"].items():
        if cat_stats["total"] > 0:
            st.sidebar.markdown(f"""
            <div style="padding: 5px; margin: 5px 0; background-color: {cat_stats['color']}20; border-radius: 3px;">
                <strong>{cat_stats['name']}</strong><br>
                {cat_stats['answered']}/{cat_stats['total']} ({cat_stats['percentage']:.0f}%)
            </div>
            """, unsafe_allow_html=True)
    
    st.sidebar.divider()
    
    # Navigation controls
    st.sidebar.markdown("## 🧭 Navegação")
    
    # Category filter
    cat_options = ["all"] + list(QUESTION_CATEGORIES.keys())
    cat_labels = ["Todas"] + [QUESTION_CATEGORIES[k]["name"] for k in QUESTION_CATEGORIES.keys()]
    cat_choice = st.sidebar.selectbox(
        "Filtrar por categoria",
        options=cat_options,
        format_func=lambda x: cat_labels[cat_options.index(x)],
        index=cat_options.index(st.session_state.get("filter_category", "all"))
    )
    st.session_state["filter_category"] = cat_choice
    
    # Other filters
    show_unanswered = st.sidebar.checkbox("Apenas não respondidas", 
                                        value=st.session_state.get("show_only_unanswered", False))
    st.session_state["show_only_unanswered"] = show_unanswered
    
    # Question selection
    filtered_questions = _filter_questions(questions, cat_choice or "all", show_unanswered, stats["answered_ids"])
    if filtered_questions:
        labels = [f"Q{q['_display_number']} {'✓' if q['_qid'] in stats['answered_ids'] else '○'}" 
                 for q in filtered_questions]
        selected_q = st.sidebar.selectbox("Ir para questão", 
                                        options=filtered_questions, 
                                        format_func=lambda q: labels[filtered_questions.index(q)])
        if st.sidebar.button("📍 Ir", use_container_width=True):
            if selected_q:
                st.session_state["current_idx"] = selected_q["_qid"]
                st.rerun()
    
    st.sidebar.divider()
    
    # Timer controls
    st.sidebar.markdown("## ⏱️ Tempo")
    show_timer = st.sidebar.checkbox("Mostrar cronômetro", value=st.session_state.get("show_timer", True))
    st.session_state["show_timer"] = show_timer
    
    if show_timer:
        st.sidebar.markdown(f"**Tempo decorrido:** {_format_time(int(stats['time_elapsed']))}")
        st.sidebar.markdown(f"**Tempo restante:** {_format_time(stats['time_remaining'])}")
    
    st.sidebar.divider()
    
    # Import/Export
    st.sidebar.markdown("## 💾 Dados")
    
    # Import
    uploaded = st.sidebar.file_uploader("Importar respostas", type=["json"], 
                                       accept_multiple_files=False)
    if uploaded is not None:
        _handle_import(uploaded)
    
    # Export
    col1, col2 = st.sidebar.columns(2)
    with col1:
        _render_export_button("JSON", "json", questions)
    with col2:
        _render_export_button("CSV", "csv", questions)


def _filter_questions(questions: List[Dict[str, Any]], category: str, 
                     only_unanswered: bool, answered_ids: set) -> List[Dict[str, Any]]:
    """Filter questions based on criteria."""
    filtered = questions
    
    if category != "all":
        filtered = [q for q in filtered if q["_category"] == category]
    
    if only_unanswered:
        filtered = [q for q in filtered if q["_qid"] not in answered_ids]
    
    return filtered


def _handle_import(uploaded_file) -> None:
    """Handle file import with validation."""
    try:
        data = json.load(uploaded_file)
        if isinstance(data, dict):
            imported = 0
            for k, v in data.items():
                try:
                    qid = int(k)
                    if isinstance(v, str) and v.strip() and v.strip().upper() in "ABCDE":
                        st.session_state["answers"][qid] = v.strip().upper()
                        imported += 1
                except (ValueError, TypeError):
                    continue
            st.sidebar.success(f"✅ Importadas {imported} respostas")
        else:
            st.sidebar.error("❌ Formato JSON inválido")
    except Exception as e:
        st.sidebar.error(f"❌ Erro na importação: {e}")


def _render_export_button(label: str, format_type: str, questions: List[Dict[str, Any]]) -> None:
    """Render export button with data generation."""
    if format_type == "json":
        data = json.dumps(st.session_state["answers"], ensure_ascii=False, indent=2)
        mime_type = "application/json"
        filename = f"respostas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    else:  # CSV
        df = _generate_results_dataframe(questions)
        data = df.to_csv(index=False)
        mime_type = "text/csv"
        filename = f"respostas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    st.download_button(
        label=f"📥 {label}",
        data=data.encode("utf-8"),
        file_name=filename,
        mime=mime_type,
        use_container_width=True,
    )


def _render_question_content(question: Dict[str, Any]) -> None:
    """Render question content with enhanced formatting."""
    # Question header
    category_info = QUESTION_CATEGORIES.get(question["_category"], {"name": "Desconhecido", "color": "#999"})
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"""
        <div style="padding: 10px; background-color: {category_info['color']}20; border-radius: 5px; margin-bottom: 15px;">
            <h2 style="margin: 0; color: {category_info['color']};">
                Questão {question['_display_number']} - {category_info['name']}
            </h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        # Question metadata
        metadata_items = []
        if question["_has_roman_numerals"]:
            metadata_items.append("📝 Itens")
        if question["_has_table"]:
            metadata_items.append("📊 Tabela")
        if question["_has_image"]:
            metadata_items.append("🖼️ Imagem")
        
        if metadata_items:
            st.markdown("**Contém:** " + " | ".join(metadata_items))
    
    # Question text
    question_text = question.get("question_text", "").strip()
    if question_text:
        st.markdown(question_text)
    
    # Roman numerals
    romans = question.get("roman_numerals")
    if isinstance(romans, list) and romans:
        st.markdown("#### 📋 Analise as afirmações:")
        for i, item in enumerate(romans, 1):
            st.markdown(f"**{['I', 'II', 'III', 'IV', 'V'][i-1]}.** {item}")
    
    # Table data
    table_raw = question.get("table_data")
    df = _parse_table_data(table_raw)
    if df is not None and not df.empty:
        st.markdown("#### 📊 Dados:")
        st.dataframe(df, use_container_width=True)
    elif isinstance(table_raw, str) and table_raw.strip():
        with st.expander("📊 Ver dados tabulares"):
            st.code(table_raw.strip(), language="text")
    
    # Image caption
    caption = question.get("image_caption")
    if isinstance(caption, str) and caption.strip():
        st.markdown("#### 🖼️ Referência visual:")
        st.info(caption.strip())


def _render_answer_section(question: Dict[str, Any]) -> None:
    """Render answer selection with enhanced UI."""
    qid = question["_qid"]
    options = question.get("_options_list", [])
    current_answer = st.session_state["answers"].get(qid)
    
    if not options:
        st.warning("⚠️ Esta questão não possui alternativas válidas no arquivo.")
        return
    
    st.markdown("#### 🎯 Escolha sua resposta:")
    
    # Create radio buttons with better formatting
    option_letters = [letter for letter, _ in options]
    
    # Find current selection index
    current_index = None
    if current_answer in option_letters:
        current_index = option_letters.index(current_answer)
    
    selected = st.radio(
        "Alternativas:",
        options=option_letters,
        format_func=lambda x: f"**{x})** {next((text for letter, text in options if letter == x), '')}",
        index=current_index,
        key=f"answer_{qid}",
    )
    
    # Update answer in session state
    if selected:
        st.session_state["answers"][qid] = selected
        st.session_state["last_activity"] = time.time()
    
    # Notes section
    st.markdown("#### 📝 Observações (opcional):")
    notes = st.text_area(
        "Adicione suas observações sobre esta questão:",
        value=st.session_state["notes"].get(qid, ""),
        key=f"notes_{qid}",
        height=100,
        placeholder="Ex: Dúvidas, raciocínio, observações..."
    )
    
    if notes != st.session_state["notes"].get(qid, ""):
        st.session_state["notes"][qid] = notes
        st.session_state["last_activity"] = time.time()


def _render_navigation_controls(question: Dict[str, Any], total_questions: int) -> None:
    """Render navigation controls."""
    qid = question["_qid"]
    
    col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
    
    with col1:
        if st.button("⬅️ Anterior", disabled=qid == 0, use_container_width=True):
            st.session_state["current_idx"] = max(0, qid - 1)
            st.rerun()
    
    with col2:
        if st.button("➡️ Próxima", disabled=qid == total_questions - 1, use_container_width=True):
            st.session_state["current_idx"] = min(total_questions - 1, qid + 1)
            st.rerun()
    
    with col3:
        if qid in st.session_state["answers"]:
            if st.button("🗑️ Limpar", use_container_width=True):
                st.session_state["answers"].pop(qid, None)
                st.rerun()
    
    with col4:
        if st.button("🏁 Finalizar", type="primary", use_container_width=True):
            st.session_state["show_summary"] = True
            st.rerun()


def _render_summary(questions: List[Dict[str, Any]], stats: Dict[str, Any]) -> None:
    """Render comprehensive summary with analysis."""
    st.markdown("# 📋 Resumo do Simulado")
    
    # Overall statistics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total de questões", stats["total"])
    with col2:
        st.metric("Respondidas", stats["answered"], f"{stats['percentage']:.1f}%")
    with col3:
        st.metric("Não respondidas", stats["remaining"])
    with col4:
        st.metric("Tempo total", _format_time(int(stats["time_elapsed"])))
    
    # Progress visualization
    st.progress(stats["percentage"] / 100, text=f"Progresso: {stats['percentage']:.1f}%")
    
    # Category breakdown
    st.markdown("## 📊 Desempenho por Categoria")
    for cat_id, cat_stats in stats["category_stats"].items():
        if cat_stats["total"] > 0:
            st.markdown(f"""
            <div style="padding: 15px; margin: 10px 0; background-color: {cat_stats['color']}20; 
                        border-left: 5px solid {cat_stats['color']}; border-radius: 5px;">
                <h4 style="margin: 0 0 10px 0; color: {cat_stats['color']};">{cat_stats['name']}</h4>
                <p style="margin: 0;">
                    <strong>{cat_stats['answered']}</strong> de <strong>{cat_stats['total']}</strong> questões 
                    (<strong>{cat_stats['percentage']:.1f}%</strong>)
                </p>
            </div>
            """, unsafe_allow_html=True)
    
    # Detailed results table
    st.markdown("## 📝 Respostas Detalhadas")
    df = _generate_results_dataframe(questions)
    
    # Add filters for the summary table
    col1, col2 = st.columns(2)
    with col1:
        show_filter = st.selectbox("Mostrar:", ["Todas", "Respondidas", "Não respondidas"])
    with col2:
        category_filter = st.selectbox("Categoria:", 
                                     ["Todas"] + [cat["name"] for cat in QUESTION_CATEGORIES.values()])
    
    # Apply filters
    filtered_df = df.copy()
    if show_filter == "Respondidas":
        filtered_df = filtered_df[filtered_df["Resposta"] != ""]
    elif show_filter == "Não respondidas":
        filtered_df = filtered_df[filtered_df["Resposta"] == ""]
    
    if category_filter != "Todas":
        filtered_df = filtered_df[filtered_df["Categoria"] == category_filter]
    
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)
    
    # Action buttons
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🔄 Continuar Simulado", use_container_width=True):
            st.session_state["show_summary"] = False
            st.rerun()
    
    with col2:
        if st.button("🔄 Reiniciar Simulado", use_container_width=True):
            st.session_state.clear()
            st.rerun()
    
    with col3:
        _render_export_button("📥 Exportar Resultados", "csv", questions)


def _generate_results_dataframe(questions: List[Dict[str, Any]]) -> pd.DataFrame:
    """Generate comprehensive results DataFrame."""
    records = []
    for q in questions:
        qid = q["_qid"]
        answer_letter = st.session_state["answers"].get(qid, "")
        answer_text = ""
        
        if answer_letter:
            answer_text = next((text for letter, text in q.get("_options_list", []) 
                              if letter == answer_letter), "")
        
        category_name = QUESTION_CATEGORIES.get(q["_category"], {"name": "Desconhecido"})["name"]
        
        records.append({
            "Questão": q.get("_display_number", ""),
            "Categoria": category_name,
            "Resposta": answer_letter,
            "Texto da Resposta": answer_text,
            "Tem Itens": "Sim" if q["_has_roman_numerals"] else "Não",
            "Tem Tabela": "Sim" if q["_has_table"] else "Não",
            "Tem Imagem": "Sim" if q["_has_image"] else "Não",
            "Observações": st.session_state["notes"].get(qid, ""),
        })
    
    return pd.DataFrame(records)


# ============================================================================
# Main Application
# ============================================================================

def main() -> None:
    """Main application function."""
    st.set_page_config(
        page_title="Simulado ENADE História 2014",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better styling
    st.markdown("""
    <style>
    .main > div {
        padding-top: 2rem;
    }
    .stRadio > div {
        gap: 0.5rem;
    }
    .stProgress .st-bo {
        background-color: #f0f0f0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown("""
    # 📚 Simulado ENADE — História (Licenciatura) — 2014
    *Sistema interativo de simulado com cronômetro, estatísticas e exportação de resultados*
    """)
    
    # Load data
    path, questions, metadata = load_questions()
    
    if not questions:
        st.error("❌ Não foi possível carregar as questões. Verifique se o arquivo JSON está presente no diretório.")
        st.info("ℹ️ O arquivo deve estar no mesmo diretório do app.py e conter a estrutura esperada.")
        return
    
    # Initialize session state
    _initialize_session_state(len(questions))
    
    # Calculate statistics
    stats = _calculate_statistics(questions)
    
    # Show file info
    with st.expander("ℹ️ Informações do arquivo"):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Arquivo", os.path.basename(path))
            st.metric("Tamanho", f"{metadata.get('file_size', 0) / 1024:.1f} KB")
        with col2:
            st.metric("Total de questões", metadata.get("total_questions", 0))
            st.metric("Blocos", metadata.get("total_blocks", 0))
        with col3:
            st.metric("Com itens romanos", metadata.get("questions_with_romans", 0))
            st.metric("Com tabelas", metadata.get("questions_with_tables", 0))
    
    # Render sidebar
    _render_enhanced_sidebar(stats, questions)
    
    # Show summary or question
    if st.session_state.get("show_summary", False):
        _render_summary(questions, stats)
    else:
        # Timer
        _render_timer()
        
        # Current question
        current_idx = st.session_state["current_idx"]
        if 0 <= current_idx < len(questions):
            current_question = questions[current_idx]
            
            # Question content
            _render_question_content(current_question)
            
            st.divider()
            
            # Answer section
            _render_answer_section(current_question)
            
            st.divider()
            
            # Navigation
            _render_navigation_controls(current_question, len(questions))
        else:
            st.error("❌ Índice de questão inválido")


if __name__ == "__main__":
    main()


