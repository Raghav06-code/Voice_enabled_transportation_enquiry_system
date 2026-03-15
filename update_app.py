import pathlib

path = pathlib.Path(__file__).parent / 'app.py'
text = path.read_text(encoding='utf-8')
start = text.find('if st.button("Ask Transport Query")')
if start == -1:
    raise SystemExit('start not found')

before = text[:start]

new_block = '''if st.button("Ask Transport Query"):
    # Run your existing voice_control.py script
    result = subprocess.run(
        ["python", "voice_control.py"],
        capture_output=True,
        text=True
    )

    output = result.stdout.strip()

    if result.returncode != 0:
        st.error("The voice control script failed to run.")
        st.text(f"Exit code: {result.returncode}\n\nSTDOUT:\n{result.stdout}\n\nSTDERR:\n{result.stderr}")
    elif not output:
        st.error("No output was returned from the voice control script. Make sure your microphone is available and permissions are granted.")
        st.text(f"STDOUT:\n{result.stdout}\n\nSTDERR:\n{result.stderr}")
    else:
        try:
            data = json.loads(output)
            st.write(f"📝 Recognized ({data['lang']}): {data['text']}")
            st.write(f"🔊 Assistant: {data['reply']}")
        except json.JSONDecodeError:
            st.error("The voice control script returned non-JSON output.")
            st.text(f"Raw output:\n{output}")
'''

path.write_text(before + new_block, encoding='utf-8')
print('updated app.py')
