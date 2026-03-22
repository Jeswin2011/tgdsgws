from google import genai
from google.genai import types
import config
import io
import streamlit as st


css="""
<style>
.history-wrap{
max-height:
max-height: 420px;
overflow-y:auto;
padding-right:5px;
}

.qa-card{
border:1px solid blue;
background:"white";
border-radius:10px;
padding:10px;
margin:10px;
box-shadow:0 1px 2px rgba(0,0,0,0.04);
}
.q{
font-weight:700;
color:"grey;
}
.a{
white-space:pre-wrap;
color:"blue";
}
</style>

"""
client=genai.Client(api_key=config.GEMINI_API_KEY)

def generate_response(prompt,temperature=0.3):
    try:
        contents=[types.Content(role="user", parts=[types.Part.from_text(text=prompt)])]
        config_params=types.GenerateContentConfig(temperature=temperature)
        response=client.models.generate_content(model="gemini-3-flash-preview", contents=contents,config=config_params)
        return response.text
    except Exception as e:
        return f"Error : {e}"
def export_bytes(history):
    text="".join([f" Q{i}: {h['question']}\n A{i}: {h['answer']}\n\n" for i,h in enumerate(history,1)])
    return io.BytesIO(text.encode("utf-8"))
    
def ui_setup():
    st.set_page_config(page_title="Ai teaching assistant",layout="centered")
    st.title("Ai teaching assistant")
    st.write("Welcome! you can ask me about various subjects and I will provide the answer.")
    st.session_state.setdefault("history",[])
    col_clear,col_export=st.columns([1,2])
    with col_clear:
        if st.button("Clear Conversation"):
            st.session_state.history=[]
            st.rerun()
    with col_export:
        if st.session_state.history:
            st.download_button(label="Export cchat history",data=export_bytes(st.session_state.history),file_name="history.txt",mime="text/plain")
            



    user_input=st.text_input("Enter your question here: ")
    if st.button("Ask"):
        q=user_input.strip()
        if q:
            with st.spinner("generating AI response....."):
                a=generate_response(user_input)
            st.session_state.history.insert(0,{"question":q, "answer":a})
            st.rerun()
        else:
            st.warning("Please enter the question before clicking Ask button")
    st.markdown("Conversation history")
    st.markdown(css,unsafe_allow_html=True)

    cards=[]
    for i, h in enumerate(st.session_state.history,1):
        cards.append(f' <div class="qa-card"> <div class="q"> Q{i}:{h["question"]} </div> <div class="a"> A{i}:{h["question"]} </div> </div> ')
    st.markdown('<div class="history-wrap">'+"".join(cards)+'</div>',unsafe_allow_html=True)


if __name__=="__main__":
    ui_setup()