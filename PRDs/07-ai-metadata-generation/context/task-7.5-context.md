# Task 7.5: Implement Manual Override & Refinement System

## 1. Objective
Build a comprehensive, multi-view user interface using Streamlit that allows a user to review, edit, and approve all AI-generated metadata, including titles, descriptions, and platform-specific adaptations.

## 2. Research & Analysis - Advanced Streamlit UI

This UI needs to handle a more complex data structure than previous interfaces. The best approach is to use a combination of `st.tabs` for layout and `st.session_state` for robust state management.

- **`st.tabs`**: This component is perfect for separating the different categories of metadata (titles, descriptions, etc.) into clean, manageable views. This prevents the UI from becoming cluttered.
- **`st.session_state`**: This is the most critical component. We will load the entire generated metadata object into `st.session_state` at the beginning. Every widget (text box, radio button) will read its value from and save its changes back to this central state object. This ensures that edits made in one tab are preserved when the user navigates to another.
- **Interactive Widgets**: We will use widgets like `st.radio`, `st.selectbox`, `st.text_input`, and `st.text_area` to allow users to both select from AI suggestions and manually type in their own refinements.

## 3. UI/UX and Implementation Plan

### File Structure
- **UI Main Script:** `src/ui/metadata_editor.py`
- **Manual Tests:** `tests/manual/test_metadata_editor.md`

### State Management
The core of the app will be a session state object, initialized once.

```python
# At the start of the script
if 'metadata' not in st.session_state:
    # Load the full metadata object from a file or API call
    st.session_state.metadata = {
        'title_options': [{'text': 'AI Title 1'}, {'text': 'AI Title 2'}],
        'final_title': 'AI Title 1',
        'platforms': {
            'generic': {'description': 'Generic desc...', 'tags': ['tag1', 'tag2']},
            'tiktok': {'description': 'TikTok desc...', 'tags': ['tiktoktag']},
        }
    }
```

### UI Layout and Skeleton Code

The UI will be structured with three main tabs.

```python
# src/ui/metadata_editor.py
import streamlit as st
import json

st.set_page_config(layout="wide")
st.title("AI Metadata Editor")

# Initialize state (as shown in the State Management section)

# --- TABS ---
tab_titles, tab_details, tab_review = st.tabs(["Titles", "Descriptions & Tags", "Final Review"])

# --- Tab 1: Titles ---
with tab_titles:
    st.header("Select and Refine Title")
    
    title_options = [opt['text'] for opt in st.session_state.metadata['title_options']]
    
    # Radio buttons to select from AI options
    selected_index = st.radio(
        "Choose an AI-generated title:",
        range(len(title_options)),
        format_func=lambda i: title_options[i],
        key='selected_title_index'
    )
    
    # Update state if radio button changes
    st.session_state.metadata['final_title'] = title_options[selected_index]

    # Text input for manual editing, pre-filled with the selected title
    st.session_state.metadata['final_title'] = st.text_input(
        "Edit the final title:",
        value=st.session_state.metadata['final_title']
    )
    st.success(f"Final Title: **{st.session_state.metadata['final_title']}**")

# --- Tab 2: Descriptions & Tags ---
with tab_details:
    st.header("Edit Descriptions and Tags by Platform")
    
    platform_keys = list(st.session_state.metadata['platforms'].keys())
    selected_platform = st.selectbox("Select a platform to edit:", platform_keys)
    
    if selected_platform:
        platform_data = st.session_state.metadata['platforms'][selected_platform]
        
        st.subheader(f"Description for {selected_platform}")
        platform_data['description'] = st.text_area(
            f"Description:",
            value=platform_data['description'],
            height=200,
            key=f"desc_{selected_platform}" # Unique key for each widget
        )
        
        st.subheader(f"Tags for {selected_platform}")
        tags_as_string = "\n".join(platform_data['tags'])
        edited_tags_string = st.text_area(
            f"Tags (one per line):",
            value=tags_as_string,
            height=150,
            key=f"tags_{selected_platform}"
        )
        platform_data['tags'] = [tag.strip() for tag in edited_tags_string.split('\n') if tag.strip()]

# --- Tab 3: Final Review ---
with tab_review:
    st.header("Final Metadata Review")
    
    st.subheader("Final Title")
    st.write(st.session_state.metadata['final_title'])
    
    st.subheader("Platform-Specific Metadata")
    for platform, data in st.session_state.metadata['platforms'].items():
        with st.expander(f"View for: {platform.upper()}"):
            st.markdown("**Description:**")
            st.write(data['description'])
            st.markdown("**Tags:**")
            st.write(", ".join(data['tags']))
            
    st.subheader("Approve and Export")
    if st.button("✅ Approve and Save Metadata"):
        # In a real app, this would save the st.session_state.metadata object to a file or API
        st.success("Metadata approved!")
        st.json(st.session_state.metadata)

```

## 4. Manual Testing Checklist

Create `tests/manual/test_metadata_editor.md` with the following checks:

- [ ] **App Startup:** The app runs without errors using `streamlit run src/ui/metadata_editor.py`.
- [ ] **Initial State:** The app loads the initial AI-generated metadata correctly into all fields across all tabs.
- [ ] **Title Tab:**
    - [ ] Selecting a different radio button for a title updates the text in the edit box below it.
    - [ ] Manually editing the title in the text box updates the "Final Title" display.
    - [ ] The change made in the "Titles" tab is correctly reflected in the "Final Review" tab.
- [ ] **Descriptions & Tags Tab:**
    - [ ] Selecting a different platform from the dropdown correctly loads the description and tags for that platform.
    - [ ] Editing the description for "TikTok" and then switching to "YouTube Shorts" and back to "TikTok" shows that the edit was preserved.
    - [ ] Adding or removing a tag in the text area is correctly parsed and saved to the state.
    - [ ] Changes made here are correctly reflected in the "Final Review" tab's expanders.
- [ ] **Final Review Tab:**
    - [ ] All data displayed is read-only and accurately reflects the final selections and edits from the other tabs.
    - [ ] The expanders for each platform work correctly.
- [ ] **Approval Action:**
    - [ ] Clicking the "Approve and Save Metadata" button displays a success message.
    - [ ] The JSON output shown after approval correctly matches the state of the entire UI.
