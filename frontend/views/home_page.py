import sqlite3
import difflib
import html
import re
from urllib.parse import quote

import streamlit as st
from backend.functions.reading.models.exam_category import (
    ARTICLE_QUOTA_PER_CATEGORY,
    EXAM_CATEGORY_RULES,
)
from backend.functions.reading.services.article_ingestion_service import (
    ArticleIngestionService,
)
from backend.functions.reading.services.article_service import ArticleService
from backend.functions.reading.services.exam_service import ExamService
from backend.shared.timer import (
    create_deadline,
)

from backend.functions.writting.ai.writing_analyzer import analyze_writing
from backend.functions.writting.sample_translations import SAMPLE_TRANSLATIONS
from backend.functions.writting.writing_content import (
    STRUCTURE_SENTENCES,
    STRUCTURE_SENTENCE_TRANSLATIONS,
    STRUCTURE_WORD_HINTS,
    load_sentence_structures,
    load_writing_samples,
)
from backend.functions.reading.tools.translation_tool import (
    translate_finnish_to_vietnamese,
)
from views.exam_page import (
    render_exam,
    render_exam_results,
    render_exam_timer,
    render_tutor,
)

# Compact UI (safe)
st.markdown(
    """
<style>
.block-container {
    padding-top: 3rem;
    padding-bottom: 0.5rem;
}

h1, h2, h3 {
    margin-bottom: 0.3rem !important;
}
</style>
""",
    unsafe_allow_html=True,
)


def _clear_exam_answers():
    for index in range(1, len(st.session_state.get("questions", [])) + 1):
        st.session_state.pop(f"q{index}", None)


def _clear_assessment():
    _clear_exam_answers()

    for key in (
        "article_id",
        "article_ids",
        "exam_articles",
        "content",
        "level",
        "subject",
        "questions",
        "exam_active",
        "exam_deadline",
        "exam_auto_submitted",
        "exam_result",
        "example_exam",
    ):
        st.session_state.pop(key, None)


def _render_article_form(show_start_button=True):

    article_error = st.session_state.pop("_article_error", None)

    if article_error:
        st.warning(article_error)

    content = st.text_area("Article Content", height=250, key="home_content")
    st.caption(
        "User-provided text is processed for this practice session only. "
        "It is not saved to the database or used in Example Exams. "
        "The text is sent to the configured AI provider for analysis."
    )

    if st.button("Analyze Reading", use_container_width=True):
        result = ArticleService.process_article(content)

        if not result["success"]:
            _clear_assessment()
            st.session_state["_article_error"] = result["message"]
            st.rerun()

        st.session_state["article_id"] = result["article_id"]
        st.session_state.pop("example_exam", None)
        st.session_state.pop("article_ids", None)
        st.session_state.pop("exam_articles", None)
        st.session_state["content"] = content
        st.session_state["level"] = result["level"]
        st.session_state["subject"] = result["subject"]

        _clear_exam_answers()

        st.session_state["questions"] = result["questions"]

        st.session_state["exam_active"] = False

        st.session_state.pop("exam_deadline", None)
        st.session_state.pop("exam_auto_submitted", None)
        st.session_state.pop("exam_result", None)

        st.rerun()

    if "level" in st.session_state:
        subject = st.session_state.get("subject", "")

        if show_start_button:
            info_col, btn_col = st.columns([5, 1])

            with info_col:
                st.caption(
                    f"📊 Level: {st.session_state['level']} | 📚 Subject: {subject}"
                )

            with btn_col:
                if st.button("🚀", help="Start Exam"):
                    st.session_state["exam_deadline"] = create_deadline()

                    st.session_state.pop("exam_auto_submitted", None)

                    st.session_state.pop("exam_result", None)

                    st.session_state["exam_active"] = True

                    st.rerun()

        else:
            st.caption(f"📊 Level: {st.session_state['level']} | 📚 Subject: {subject}")


def _load_example_exam():

    exam = ExamService.get_random_exam()

    if not exam:
        st.warning("No example exam is available.")
        return False

    article = exam["article"]
    articles = exam.get("articles") or [article]

    st.session_state["article_id"] = article.id
    st.session_state["example_exam"] = True
    st.session_state["article_ids"] = exam.get(
        "article_ids", [sample_article.id for sample_article in articles]
    )
    st.session_state["exam_articles"] = articles
    st.session_state["content"] = article.content
    st.session_state["level"] = article.detected_level
    st.session_state["subject"] = article.subject

    _clear_exam_answers()

    st.session_state["questions"] = exam["questions"]

    st.session_state["home_content"] = article.content

    st.session_state["exam_deadline"] = create_deadline()

    st.session_state.pop("exam_auto_submitted", None)

    st.session_state.pop("exam_result", None)

    st.session_state["exam_active"] = True

    return True


def _show_ingestion_result(result):
    st.success(f"Imported {len(result['imported'])} eligible article(s).")
    if result["imported"]:
        st.dataframe(result["imported"], use_container_width=True)
    for item in result["skipped"]:
        st.info(f"Skipped “{item['title']}”: {item['reason']}")
    for item in result["failed"]:
        st.error(f"Failed “{item['title']}”: {item['reason']}")


def _render_writing_practice():
    st.title("Writing Practice")
    st.caption(
        "Luyện bài mẫu, học 100 cấu trúc câu và nhận phân tích viết bằng AI."
    )

    sample_tab, structure_tab, freeform_tab = st.tabs(
        ["1. Bài mẫu & chép chính tả", "2. 100 cấu trúc", "3. Tự luyện viết"]
    )

    with sample_tab:
        _render_dictation_practice()
    with structure_tab:
        _render_structure_practice()
    with freeform_tab:
        _render_freeform_writing()


def _render_dictation_practice():
    samples = load_writing_samples()
    if not samples:
        st.warning("Không tìm thấy bài mẫu trong README.")
        return

    st.subheader("Chọn chủ đề")
    st.session_state.setdefault("writing_selected_day", 1)
    sample_labels = {
        sample["number"]: f"Ngày {sample['number']} — {sample['topic']}"
        for sample in samples
    }
    selected_day = st.selectbox(
        "Danh sách chủ đề",
        list(sample_labels),
        index=min(
            max(st.session_state["writing_selected_day"] - 1, 0),
            len(samples) - 1,
        ),
        format_func=lambda number: sample_labels[number],
        key="writing_topic_select",
    )
    st.session_state["writing_selected_day"] = selected_day

    selected = next(
        (
            sample
            for sample in samples
            if sample["number"] == st.session_state["writing_selected_day"]
        ),
        samples[0],
    )

    st.divider()
    st.subheader(f"Ngày {selected['number']}: {selected['title']}")
    st.caption(f"Chủ đề: {selected['topic']}")

    st.markdown("**Bài mẫu**")
    st.markdown(
        _render_clickable_sample(selected["sample"]),
        unsafe_allow_html=True,
    )
    clicked_word = st.query_params.get("writing_word")
    if clicked_word:
        translation = translate_finnish_to_vietnamese(clicked_word)
        if translation.get("error"):
            st.warning(translation["error"])
        else:
            st.info(f"**{clicked_word}**: {translation['translation']}")

    copied = st.text_area(
        "Chép lại toàn bộ bài mẫu",
        height=260,
        key=f"writing_dictation_{selected['number']}",
        placeholder="Nhìn bài mẫu, sau đó chép lại ở đây...",
    )

    if st.button(
        "Nộp bài chính tả",
        key=f"writing_submit_dictation_{selected['number']}",
        use_container_width=True,
    ):
        st.session_state[f"writing_dictation_submitted_{selected['number']}"] = True
        st.rerun()

    if st.session_state.get(
        f"writing_dictation_submitted_{selected['number']}"
    ):
        _render_dictation_comparison(selected["sample"], copied)
        st.subheader("Bản dịch tiếng Việt")
        st.markdown(SAMPLE_TRANSLATIONS[selected["number"] - 1])


def _render_clickable_sample(sample: str) -> str:
    parts = []
    tokens = re.findall(
        r"[^\W\d_]+(?:[-'][^\W\d_]+)*|[^\w]+",
        sample.replace("**", ""),
        flags=re.UNICODE,
    )
    for token in tokens:
        if re.fullmatch(r"[^\W\d_]+(?:[-'][^\W\d_]+)*", token, flags=re.UNICODE):
            word = quote(token, safe="")
            parts.append(
                f'<a href="?writing_word={word}" '
                f'style="color:#2563eb;text-decoration:underline;">'
                f"{html.escape(token)}</a>"
            )
        else:
            parts.append(html.escape(token))
    return (
        '<div style="white-space:pre-wrap;line-height:1.8;">'
        + "".join(parts)
        + "</div>"
    )


def _word_tokens(text: str) -> list[str]:
    return re.findall(r"\w+|[^\w]+", text, flags=re.UNICODE)


def _render_diff_segments(model_text: str, copied_text: str):
    model_tokens = _word_tokens(model_text)
    copied_tokens = _word_tokens(copied_text)
    matcher = difflib.SequenceMatcher(
        None,
        model_tokens,
        copied_tokens,
        autojunk=False,
    )

    model_parts = []
    copied_parts = []
    mismatch_count = 0

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        model_segment = "".join(model_tokens[i1:i2])
        copied_segment = "".join(copied_tokens[j1:j2])
        if tag == "equal":
            model_parts.append(html.escape(model_segment))
            copied_parts.append(html.escape(copied_segment))
        elif tag == "delete":
            mismatch_count += 1
            model_parts.append(
                f'<span style="background:#fecaca;color:#991b1b;text-decoration:line-through">'
                f"{html.escape(model_segment)}</span>"
            )
        elif tag == "insert":
            mismatch_count += 1
            copied_parts.append(
                f'<span style="background:#bbf7d0;color:#166534">'
                f"{html.escape(copied_segment)}</span>"
            )
        else:
            mismatch_count += 1
            model_parts.append(
                f'<span style="background:#fecaca;color:#991b1b;text-decoration:line-through">'
                f"{html.escape(model_segment)}</span>"
            )
            copied_parts.append(
                f'<span style="background:#bbf7d0;color:#166534">'
                f"{html.escape(copied_segment)}</span>"
            )

    model_html = "".join(model_parts)
    copied_html = "".join(copied_parts)
    return model_html, copied_html, mismatch_count


def _render_dictation_comparison(model_text: str, copied_text: str):
    if not copied_text.strip():
        st.warning("Hãy nhập bài chép chính tả trước khi nộp.")
        return

    model_html, copied_html, mismatch_count = _render_diff_segments(
        model_text,
        copied_text,
    )

    normalized_model = re.sub(r"\s+", " ", model_text).strip()
    normalized_copied = re.sub(r"\s+", " ", copied_text).strip()
    if normalized_model == normalized_copied:
        st.success("Chính xác! Bạn đã chép đúng toàn bộ bài mẫu.")
    else:
        st.warning(f"Phát hiện {mismatch_count} đoạn khác nhau.")

    left, right = st.columns(2)
    with left:
        st.markdown("**Bài mẫu**")
        st.markdown(
            f'<div style="white-space:pre-wrap">{model_html}</div>',
            unsafe_allow_html=True,
        )
    with right:
        st.markdown("**Bài bạn chép**")
        st.markdown(
            f'<div style="white-space:pre-wrap">{copied_html}</div>',
            unsafe_allow_html=True,
        )
    st.caption("Đỏ = nội dung bị thiếu hoặc khác; xanh = nội dung bạn đã thêm.")


def _normalize_quiz_sentence(sentence: str) -> str:
    return re.sub(
        r"\s+",
        " ",
        sentence.strip().rstrip(".,!?").casefold(),
    )


@st.fragment
def _render_structure_practice():
    structures = load_sentence_structures()
    if len(structures) != 100:
        st.warning(
            f"README hiện có {len(structures)} cấu trúc hợp lệ, cần đủ 100 câu."
        )

    st.subheader("Quiz 100 cấu trúc")
    filtered = structures
    structure_labels = {
        item["number"]: f"{item['structure']} — {item['meaning']}"
        for item in filtered
    }
    quiz_index = st.session_state.setdefault("writing_quiz_index", 0)
    quiz_index = quiz_index % len(filtered)
    selected_from_dropdown = st.selectbox(
        "100 cấu trúc cần nhớ",
        [item["number"] for item in filtered],
        index=quiz_index,
        format_func=lambda number: structure_labels[number],
        key="writing_structure_dropdown_all",
    )
    selected_dropdown_index = next(
        index
        for index, item in enumerate(filtered)
        if item["number"] == selected_from_dropdown
    )
    if selected_dropdown_index != quiz_index:
        st.session_state["writing_quiz_index"] = selected_dropdown_index
    quiz_index = selected_dropdown_index
    st.session_state["writing_quiz_index"] = quiz_index
    selected = filtered[quiz_index]

    st.progress((quiz_index + 1) / len(filtered))
    st.caption(f"Thẻ {quiz_index + 1}/{len(filtered)}")
    sentence_translation = STRUCTURE_SENTENCE_TRANSLATIONS[
        selected["number"] - 1
    ]
    word_hints = STRUCTURE_WORD_HINTS[selected["number"] - 1]

    st.markdown(
        f"""
        <div style="border:1px solid #bfdbfe;border-radius:16px;padding:24px;
        background:#f8fbff;margin:8px 0 16px 0;">
          <div style="color:#2563eb;font-weight:600;">Cấu trúc số {selected['number']}</div>
          <div style="color:#64748b;">Nhóm: {selected['group']}</div>
          <div style="color:#64748b;margin-top:6px;">Cấu trúc: {selected['meaning']}</div>
          <div style="border-top:1px solid #bfdbfe;margin-top:16px;padding-top:12px;">
            <strong>Câu hỏi — viết câu tiếng Phần Lan hoàn chỉnh:</strong>
            <div style="margin-top:6px;">{sentence_translation}</div>
          </div>
          <div style="border-top:1px solid #bfdbfe;margin-top:12px;padding-top:12px;">
            <strong>Từ gợi ý ở dạng nguyên mẫu:</strong>
            <div style="margin-top:6px;">{word_hints}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    user_answer = st.text_area(
        "Viết toàn bộ câu tiếng Phần Lan",
        height=110,
        key=f"writing_quiz_answer_{selected['number']}",
        placeholder="Tự sắp xếp từ gợi ý và chia từ cho đúng ngữ pháp...",
    )

    if st.button(
        "Kiểm tra câu",
        key=f"writing_quiz_check_{selected['number']}",
        use_container_width=True,
    ):
        normalized_user_answer = _normalize_quiz_sentence(user_answer)
        correct_answer = STRUCTURE_SENTENCES[selected["number"] - 1]
        normalized_correct_answer = _normalize_quiz_sentence(correct_answer)
        if normalized_user_answer == normalized_correct_answer:
            st.success("Chính xác! Bạn đã hoàn thành câu đúng.")
        else:
            st.error(f"Chưa đúng. Câu hoàn chỉnh: **{correct_answer}**")

    def go_to_previous_structure():
        current_index = st.session_state.get("writing_quiz_index", 0)
        next_index = max(current_index - 1, 0)
        st.session_state["writing_quiz_index"] = next_index
        st.session_state["writing_structure_dropdown_all"] = (
            filtered[next_index]["number"]
        )

    def go_to_next_structure():
        current_index = st.session_state.get("writing_quiz_index", 0)
        next_index = min(
            current_index + 1,
            len(filtered) - 1,
        )
        st.session_state["writing_quiz_index"] = next_index
        st.session_state["writing_structure_dropdown_all"] = (
            filtered[next_index]["number"]
        )

    prev_col, next_col = st.columns(2)
    with prev_col:
        if st.button(
            "← Câu trước",
            key="writing_quiz_previous",
            use_container_width=True,
            disabled=quiz_index == 0,
            on_click=go_to_previous_structure,
        ):
            pass
    with next_col:
        if st.button(
            "Câu tiếp theo →",
            key="writing_quiz_next",
            use_container_width=True,
            disabled=quiz_index >= len(filtered) - 1,
            on_click=go_to_next_structure,
        ):
            pass


def _render_freeform_writing():
    st.subheader("Tự luyện viết")
    st.caption(
        "Gửi bài viết tiếng Phần Lan để nhận đánh giá B1/B2, lỗi chính tả, "
        "ngữ pháp và gợi ý cải thiện câu."
    )
    writing = st.text_area(
        "Bài viết tiếng Phần Lan",
        height=250,
        key="writing_content",
        placeholder="Viết hoặc dán bài viết tiếng Phần Lan của bạn...",
    )

    if st.button("Phân tích bài viết", key="analyze_writing", use_container_width=True):
        st.session_state["writing_analysis_result"] = analyze_writing(writing)
        st.session_state["writing_analysis_text"] = writing

    result = st.session_state.get("writing_analysis_result")
    if not result or st.session_state.get("writing_analysis_text") != writing:
        return
    if not result["success"]:
        st.warning(result["message"])
        return

    analysis = result["analysis"]
    st.subheader(f"Ước tính cấp độ: {analysis['estimated_level']}")
    st.write(analysis["assessment"])

    if analysis["strengths"]:
        st.markdown("**Điểm mạnh**")
        for strength in analysis["strengths"]:
            st.markdown(f"- {strength}")

    if analysis["corrections"]:
        st.markdown("**Chính tả và ngữ pháp**")
        for correction in analysis["corrections"]:
            st.markdown(
                f"- `{correction['original']}` → "
                f"`{correction['corrected']}` — "
                f"{correction['explanation']}"
            )
    else:
        st.info("Không phát hiện lỗi chính tả hoặc ngữ pháp rõ ràng.")

    if analysis["sentence_suggestions"]:
        st.markdown("**Gợi ý cấu trúc câu và từ vựng**")
        for suggestion in analysis["sentence_suggestions"]:
            st.markdown(
                f"- `{suggestion['original']}` → "
                f"`{suggestion['suggestion']}` — "
                f"{suggestion['explanation']}"
            )

    st.markdown("**Bản viết lại gợi ý**")
    st.write(analysis["revised_text"])


def _render_skill_placeholder(skill_name: str, message: str):
    st.title(f"{skill_name} Practice")
    st.info(message)


def _render_article_ingestion():
    with st.expander("Build the sample-exam library from licensed feeds"):
        st.warning(
            "Only add an RSS/Atom feed when its license or written permission "
            "explicitly allows full-text storage, adaptation into questions, "
            "AI-provider processing, and display to learners. The app does "
            "not verify licensing claims or automatically crawl the example "
            "reference sites."
        )

        with st.form("licensed_feed_form"):
            publisher = st.text_input("Publisher")
            category_labels = {
                rules["label"]: category
                for category, rules in EXAM_CATEGORY_RULES.items()
            }
            selected_category_label = st.selectbox(
                "YKI article type", options=list(category_labels)
            )
            feed_url = st.text_input(
                "RSS/Atom feed URL", placeholder="https://publisher.example/rss.xml"
            )
            rights_basis = st.text_input(
                "License or written permission",
                placeholder="CC BY 4.0 or written permission",
            )
            permission_reference = st.text_input("License/permission evidence URL")
            approved_by = st.text_input("Reviewed/approved by", placeholder="Your name")
            rights_confirmed = st.checkbox(
                "I confirm this source permits storing and adapting the "
                "full text, sending it to the configured AI provider, and "
                "displaying the resulting practice exam."
            )
            add_and_crawl = st.form_submit_button(
                "Add licensed feed and import eligible articles",
                use_container_width=True,
            )

        if add_and_crawl:
            try:
                result = ArticleIngestionService.add_source_and_crawl(
                    publisher=publisher,
                    feed_url=feed_url,
                    rights_basis=rights_basis,
                    permission_reference=permission_reference,
                    approved_by=approved_by,
                    rights_confirmed=rights_confirmed,
                    exam_category=category_labels[selected_category_label],
                )
            except (ValueError, OSError) as error:
                st.error(f"Could not import the feed: {error}")
            except sqlite3.Error as error:
                st.error(f"The licensed-feed database is unavailable: {error}")
            else:
                _show_ingestion_result(result)

        try:
            sources = ArticleIngestionService.list_sources()
        except sqlite3.Error as error:
            st.error(f"The licensed-feed registry is unavailable: {error}")
            return
        if sources:
            st.caption("Registered licensed feeds")
            st.dataframe(
                [
                    {
                        "Publisher": source["publisher"],
                        "Article type": EXAM_CATEGORY_RULES[source["exam_category"]][
                            "label"
                        ],
                        "Feed": source["feed_url"],
                        "License": source["rights_basis"],
                        "Last checked": source["last_checked_at"] or "Never",
                    }
                    for source in sources
                ],
                use_container_width=True,
            )
            if st.button(
                "Fetch all registered feeds", key="crawl_all_registered_feeds"
            ):
                try:
                    feed_results = ArticleIngestionService.crawl_all_sources()
                except sqlite3.Error as error:
                    st.error(f"The licensed-feed database is unavailable: {error}")
                else:
                    for result in feed_results:
                        if "error" in result:
                            st.error(f"{result['publisher']}: {result['error']}")
                        else:
                            st.markdown(f"**{result['publisher']}**")
                            _show_ingestion_result(result)

            source_options = {
                f"{source['publisher']} — {source['feed_url']}": source["id"]
                for source in sources
            }
            selected_source = st.selectbox(
                "Run a registered feed again",
                options=list(source_options),
                key="registered_feed_to_crawl",
            )
            if st.button("Fetch and process new articles", key="crawl_registered_feed"):
                try:
                    result = ArticleIngestionService.crawl_source(
                        source_options[selected_source]
                    )
                except (ValueError, OSError) as error:
                    st.error(f"Could not import the feed: {error}")
                except sqlite3.Error as error:
                    st.error(f"The licensed-feed database is unavailable: {error}")
                else:
                    _show_ingestion_result(result)

        try:
            pool_counts = " · ".join(
                (
                    f"{rules['label']}: "
                    f"{ArticleIngestionService.remaining_article_capacity(category)} "
                    f"of {ARTICLE_QUOTA_PER_CATEGORY} slots remaining"
                )
                for category, rules in EXAM_CATEGORY_RULES.items()
            )
        except sqlite3.Error as error:
            st.error(f"The sample library is unavailable: {error}")
        else:
            st.caption("Pool counts: " + pool_counts)


def render_home():

    st.sidebar.title("YKI Reading AI Coach")

    st.session_state.setdefault("practice_section", "reading")

    if st.sidebar.button("📚 Example Reading Exam"):
        st.session_state["practice_section"] = "reading"
        if _load_example_exam():
            st.rerun()

    for section, label in (
        ("reading", "📖 Reading"),
        ("listening", "🎧 Listening"),
        ("speaking", "🗣 Speaking"),
        ("writing", "✍️ Writing"),
    ):
        if st.sidebar.button(
            label,
            key=f"practice_{section}",
            type=(
                "primary"
                if st.session_state["practice_section"] == section
                else "secondary"
            ),
        ):
            st.session_state["practice_section"] = section

    if (
        st.session_state.get("exam_active") or "exam_result" in st.session_state
    ) and st.sidebar.button("🏠 Home"):
        _clear_assessment()
        for key in (
            "home_content",
            "tutor_result",
            "tutor_question",
        ):
            st.session_state.pop(key, None)
        st.session_state["practice_section"] = "reading"
        st.rerun()

    active_section = st.session_state["practice_section"]
    if active_section == "listening":
        _render_skill_placeholder(
            "Listening",
            "Listening practice is not available yet. This section is a "
            "placeholder for future audio exercises.",
        )
        return
    if active_section == "speaking":
        _render_skill_placeholder(
            "Speaking",
            "Speaking practice is not available yet. This section is a "
            "placeholder for future speaking exercises.",
        )
        return
    if active_section == "writing":
        _render_writing_practice()
        return

    # Tutor luôn hiển thị đầy đủ phía trên
    render_tutor()

    exam_active = st.session_state.get("exam_active", False)

    if exam_active:
        with st.sidebar:
            render_exam_timer()

    if st.session_state.get("example_exam"):
        render_exam()
        render_exam_results()

    elif exam_active or "exam_result" in st.session_state:
        home_column, question_column = st.columns([1.5, 1])

        with home_column:
            if not st.session_state.get("example_exam"):
                _render_article_form(show_start_button=False)

            render_exam_results()

        with question_column:
            render_exam()

    else:
        _render_article_form()

    _render_article_ingestion()
