import streamlit as st

def time_to_seconds(time_str):
    """Converts HH:MM:SS.milliseconds into total seconds."""
    try:
        h, m, s = time_str.strip().split(':')
        return (int(h) * 3600) + (int(m) * 60) + float(s)
    except ValueError:
        return None

# --- UI Setup ---
st.set_page_config(page_title="Video Segment Cutter", page_icon="✂️")
st.title("✂️ Video Segment JSON Generator")
st.markdown("Generate precise, trimmed segment lists for your video editor.")

# --- Sidebar Inputs ---
st.sidebar.header("Video Settings")
video_name = st.sidebar.text_input("Video Name (without extension)", value="my_video")
video_duration = st.sidebar.text_input("Total Duration (HH:MM:SS.ms)", value="02:13:20.059")
num_segments = st.sidebar.number_input("Number of Segments", min_value=1, value=100, step=1)

# NEW: Starting number for the naming sequence
start_number = st.sidebar.number_input("Starting Segment Number", min_value=1, value=1, step=1)

st.sidebar.header("Trim Settings")
trim_start = st.sidebar.number_input("Trim from Start (seconds)", min_value=0.0, value=6.0, step=0.5)
trim_end = st.sidebar.number_input("Trim from End (seconds)", min_value=0.0, value=10.0, step=0.5)

# --- Generator Logic ---
if st.button("Generate Cut List", type="primary"):
    total_duration_sec = time_to_seconds(video_duration)
    
    if total_duration_sec is None:
        st.error("⚠️ Invalid time format. Please make sure it is exactly **HH:MM:SS.ms**.")
    else:
        base_length = total_duration_sec / num_segments
        
        # Safety check
        if (trim_start + trim_end) >= base_length:
            st.error(f"🚨 **Error:** Your total trims ({trim_start + trim_end}s) are longer than the length of a single segment ({base_length:.2f}s)!")
        else:
            media_filename = f"{video_name}.mp4"
            
            # Build the JSON string
            output = []
            output.append("{")
            output.append("  version: 2,")
            output.append(f"  mediaFileName: '{media_filename}',")
            output.append("  cutSegments: [")
            
            for i in range(num_segments):
                base_start = i * base_length
                base_end = (i + 1) * base_length
                
                new_start = base_start + trim_start
                new_end = base_end - trim_end
                
                # UPDATE: Add the starting number to the loop index
                current_number = i + start_number
                name = f"{current_number:03d}"
                
                output.append(f"    {{ start: {new_start:.5f}, end: {new_end:.5f}, name: '{name}', selected: true }},")
            
            output.append("  ],")
            output.append("}")
            
            final_json = "\n".join(output)
            
            # Display the result
            st.success("✅ Segments generated successfully!")
            
            # Download button
            download_name = f"{video_name}-proj.llc"
            st.download_button(
                label=f"⬇️ Download as {download_name}",
                data=final_json,
                file_name=download_name,
                mime="text/plain"
            )
            
            st.code(final_json, language="javascript")