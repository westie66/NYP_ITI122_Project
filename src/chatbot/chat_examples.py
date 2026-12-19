from pathlib import Path
from zipfile import BadZipFile
from xml.etree.ElementTree import ParseError

import gradio as gr
from openpyxl import load_workbook


EXAMPLES = Path(__file__).with_name("examples.xlsx")


def read_examples(path=EXAMPLES):
    try:
        workbook = load_workbook(path, read_only=True, data_only=True)
        try:
            rows = workbook.worksheets[0].iter_rows(min_row=2, max_col=1, values_only=True)
            prompts = dict.fromkeys(
                value.strip() for (value,) in rows if isinstance(value, str) and value.strip()
            )
        finally:
            workbook.close()
    except (OSError, BadZipFile, ParseError, ValueError, KeyError, IndexError):
        return [], "Could not read examples.xlsx. Check the file and click Reload examples."
    return list(prompts), "" if prompts else "Add prompts in column A starting at A2."


def reload_examples():
    prompts, warning = read_examples()
    return gr.Dropdown(choices=prompts, value=None), warning


def build_chat(fn):
    prompts, warning = read_examples()
    with gr.Blocks() as demo:
        with gr.Row():
            examples = gr.Dropdown(choices=prompts, value=None, label="Example questions", scale=4)
            reload_button = gr.Button("Reload examples")
        status = gr.Markdown(warning)
        chat = gr.ChatInterface(fn=fn)
        examples.input(lambda prompt: prompt or "", examples, chat.textbox, queue=False)
        reload_button.click(reload_examples, outputs=[examples, status])
    return demo
