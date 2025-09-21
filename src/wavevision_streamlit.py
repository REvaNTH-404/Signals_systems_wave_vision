import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import io
from datetime import datetime

from operations import (
    time_scaling,
    amplitude_scaling,
    time_shifting,
    time_reversal,
    signal_addition,
    signal_multiplication
)

def generate_base_signal(t, amp=1, freq=1):
    return amp * np.sin(2 * np.pi * freq * t)

# --- F1 Racing / Speed Theme Colors ---
F1_BG = "#181818"
F1_PANEL = "#232323"
F1_ACCENT = "#e10600"
F1_LABEL = "#f4f4f4"
F1_ENTRY_BG = "#282828"
F1_SEPARATOR = F1_ACCENT  # Add this line after your other F1 color variables

st.set_page_config(page_title="WaveVision", layout="wide")

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@700&display=swap');
    .modern-title {{
        color: {F1_ACCENT};
        text-align: center;
        font-family: 'Montserrat', 'Segoe UI', 'Roboto', Arial, sans-serif;
        font-size: 3.5rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        margin: 0.5em 0 0.2em 0;
        line-height: 1.1;
    }}
    </style>
    <div style="background-color:{F1_BG};padding:0;margin:0">
        <h1 class="modern-title">
            🏎️ WAVE VISION 🏎️
        </h1>
    </div>
    """,
    unsafe_allow_html=True
)

with st.sidebar:
    st.markdown(
        r'''
        <div style="background:#232323;padding:12px 16px;border-radius:10px;margin-bottom:16px;color:#f4f4f4;">
        <b>Signal Operations Formulas</b><br>
        <ul style="margin:0 0 0 1em;padding:0;font-size:1.1em;">
        <li>Time Scaling: <code>x(at)</code></li>
        <li>Time Shifting: <code>x(t - t_0)</code></li>
        <li>Time Reversal: <code>x(-t)</code></li>
        <li>Addition: <code>x_1(t) + x_2(t)</code></li>
        <li>Multiplication: <code>x_1(t) \times x_2(t)</code></li>
        </ul>
        </div>
        ''',
        unsafe_allow_html=True
    )
    # ...existing code...
    st.markdown(
        f"<div style='color:{F1_ACCENT};font-size:1.5rem;font-family:Arial Black;'>Signal 1</div>",
        unsafe_allow_html=True
    )
    sig_type = st.selectbox("Type", ["Sine", "Step", "Ramp", "Impulse", "Sawtooth"])
    amp = st.number_input("Amplitude 1", value=1.0, step=1.0, format="%.2f")
    freq = st.number_input("Frequency 1", value=1.0, step=1.0, format="%.2f")

    st.markdown(
        f"<div style='color:{F1_ACCENT};font-size:1.5rem;font-family:Arial Black;'>Discrete Signal</div>",
        unsafe_allow_html=True
    )
    is_discrete = st.checkbox("Discrete", value=False)
    num_samples = st.number_input("Samples", min_value=2, max_value=1000, value=20, step=1)

    st.markdown(
        f"<div style='color:{F1_ACCENT};font-size:1.5rem;font-family:Arial Black;'>Operations</div>",
        unsafe_allow_html=True
    )
    shift_param = st.slider("Time Shifting", -2.0, 2.0, 0.0, 0.01)
    scaling_param = st.slider("Time Scaling", 0.1, 3.0, 1.0, 0.01)
    amplitude_scaling_param = st.slider("Amplitude Scaling", 0.1, 3.0, 1.0, 0.01)

    st.markdown(
        f"<div style='color:{F1_ACCENT};font-size:1.5rem;font-family:Arial Black;'>Menu</div>",
        unsafe_allow_html=True
    )
    menu_ops = ["None", "Signal Addition", "Signal Multiplication", "Time Reversal"]
    menu_operation = st.selectbox("Operation", menu_ops)

    # Signal 2 controls
    if menu_operation in ["Signal Addition", "Signal Multiplication"]:
        st.markdown(
            f"<div style='color:{F1_ACCENT};font-size:1.2rem;font-family:Arial Black;'>Signal 2</div>",
            unsafe_allow_html=True
        )
        sig2_type = st.selectbox("Type 2", ["Sine", "Step", "Ramp", "Impulse", "Sawtooth"])
        amp2 = st.number_input("Amplitude 2", value=1.0, step=1.0, format="%.2f")
        freq2 = st.number_input("Frequency 2", value=1.0, step=1.0, format="%.2f")
        shift_param2 = st.slider("Time Shift 2", -2.0, 2.0, 0.0, 0.01)
        scaling_param2 = st.slider("Time Scaling 2", 0.1, 3.0, 1.0, 0.01)
        amplitude_scaling_param2 = st.slider("Amplitude Scaling 2", 0.1, 3.0, 1.0, 0.01)
        op_mode = None
    else:
        sig2_type = None
        amp2 = None
        freq2 = None
        shift_param2 = None
        scaling_param2 = None
        amplitude_scaling_param2 = None
        op_mode = None

    if menu_operation == "Time Reversal":
        reversal_target = st.selectbox("Reverse Target", ["Original", "Processed"])
    else:
        reversal_target = None

    if menu_operation in ["Signal Addition", "Signal Multiplication"]:
        reverse_signal1 = st.checkbox("Reverse Signal 1 (before operation)", value=False)
        reverse_signal2 = st.checkbox("Reverse Signal 2 (before operation)", value=False)
    elif menu_operation == "None":
        reverse_signal1 = st.checkbox("Reverse Signal 1", value=False)
        reverse_signal2 = False
    else:
        reverse_signal1 = False
        reverse_signal2 = False

    # Controls for shifting and reversing the result (sum/product)
    if menu_operation in ["Signal Addition", "Signal Multiplication"]:
        st.markdown(f"<div style='color:{F1_ACCENT};font-size:1.2rem;font-family:Arial Black;'>Result Signal Controls</div>", unsafe_allow_html=True)
        result_shift = st.slider("Result Time Shift", -2.0, 2.0, 0.0, 0.01)
        result_reverse = st.checkbox("Time Reversal (Result)", value=False)
    else:
        result_shift = 0.0
        result_reverse = False

 # --- Signal Generation ---
# Use a fixed time window [0, 1] so frequency controls the number of cycles in the plot
t_input = np.linspace(0, 1, num_samples if is_discrete else 500)
def get_signal(t, amp, freq, sig_type):
    if sig_type == "Sine":
        return generate_base_signal(t, amp=amp, freq=freq)
    elif sig_type == "Step":
        return amp * np.heaviside(t, 1)
    elif sig_type == "Ramp":
        return amp * t
    elif sig_type == "Impulse":
        s = np.zeros_like(t)
        s[len(s)//2] = amp
        return s
    elif sig_type == "Sawtooth":
        return amp * (2 * (freq * t - np.floor(0.5 + freq * t)))
    else:
        return generate_base_signal(t, amp=amp, freq=freq)

# --- Signal 1 (original and processed) ---
s_input = get_signal(t_input, amp, freq, sig_type)
t_processed, s_processed = t_input, s_input
t_processed, s_processed = time_shifting(t_processed, s_processed, shift_param)
t_processed, s_processed = time_scaling(t_processed, s_processed, scaling_param)
t_processed, s_processed = t_processed, amplitude_scaling(s_processed, amplitude_scaling_param)

# --- Apply time reversal if selected ---
if reverse_signal1:
    t_input_rev, s_input_rev = time_reversal(t_input, s_input)
    t_processed_rev, s_processed_rev = time_reversal(t_processed, s_processed)
else:
    t_input_rev, s_input_rev = t_input, s_input
    t_processed_rev, s_processed_rev = t_processed, s_processed

# --- Signal 2 (if needed) ---
if menu_operation in ["Signal Addition", "Signal Multiplication"]:
    s2 = get_signal(t_input, amp2, freq2, sig2_type)
    t2, s2 = time_shifting(t_input, s2, shift_param2)
    t2, s2 = time_scaling(t2, s2, scaling_param2)
    t2, s2 = t2, amplitude_scaling(s2, amplitude_scaling_param2)
    t2_processed, s2_processed = t2, s2
    # Also keep original signal 2 (before processing)
    t2_original = t_input
    s2_original = get_signal(t_input, amp2, freq2, sig2_type)
    # --- Apply time reversal if selected ---
    if reverse_signal2:
        t2_original_rev, s2_original_rev = time_reversal(t2_original, s2_original)
        t2_processed_rev, s2_processed_rev = time_reversal(t2_processed, s2_processed)
    else:
        t2_original_rev, s2_original_rev = t2_original, s2_original
        t2_processed_rev, s2_processed_rev = t2_processed, s2_processed
else:
    t2, s2 = None, None
    t2_processed, s2_processed = None, None
    t2_original, s2_original = None, None
    t2_original_rev, s2_original_rev = None, None
    t2_processed_rev, s2_processed_rev = None, None

# --- Operations ---

t_sum, s_sum = None, None
t_mul, s_mul = None, None
if menu_operation == "Signal Addition":
    # Always use Processed Signal 1 + Processed Signal 2
    t1_use, s1_use = t_processed_rev, s_processed_rev
    t2_use, s2_use = t2_processed_rev, s2_processed_rev
    min_len = min(len(s1_use), len(s2_use))
    t_sum = t1_use[:min_len]
    s_sum = signal_addition(s1_use, s2_use)
    # Apply result shift and reversal
    t_sum_shifted, s_sum_shifted = time_shifting(t_sum, s_sum, result_shift)
    if result_reverse:
        t_sum_final, s_sum_final = time_reversal(t_sum_shifted, s_sum_shifted)
    else:
        t_sum_final, s_sum_final = t_sum_shifted, s_sum_shifted
elif menu_operation == "Signal Multiplication":
    # Always use Processed Signal 1 × Processed Signal 2
    t1_use, s1_use = t_processed_rev, s_processed_rev
    t2_use, s2_use = t2_processed_rev, s2_processed_rev
    min_len = min(len(s1_use), len(s2_use))
    t_mul = t1_use[:min_len]
    s_mul = signal_multiplication(s1_use, s2_use)
    # Apply result shift and reversal
    t_mul_shifted, s_mul_shifted = time_shifting(t_mul, s_mul, result_shift)
    if result_reverse:
        t_mul_final, s_mul_final = time_reversal(t_mul_shifted, s_mul_shifted)
    else:
        t_mul_final, s_mul_final = t_mul_shifted, s_mul_shifted


# --- Plotting ---
fig, ax = plt.subplots(facecolor=F1_BG)
ax.set_facecolor(F1_BG)
color_original = "#e10600"
color_processed = "#00e1d2"
color_signal2 = "#f7c873"
color_sum = "#6a7fdb"
color_product = "#ff7f50"
color_reversed = "#ff00ff"

# --- Time Reversal mode: define t_rev, s_rev for plotting and axes ---
t_rev, s_rev = None, None
if menu_operation == "Time Reversal":
    if 'reversal_target' in locals() and reversal_target == "Original":
        t_rev, s_rev = t_input_rev, s_input_rev
    elif 'reversal_target' in locals() and reversal_target == "Processed":
        t_rev, s_rev = t_processed_rev, s_processed_rev

ax.axhline(0, color=F1_SEPARATOR, linewidth=1)
ax.axvline(0, color=F1_SEPARATOR, linewidth=1)

# --- Only show signals involved in the selected operation mode ---
    # ...existing code...
if menu_operation == "Signal Addition" and t_sum is not None and s_sum is not None:
    # Show only the two signals being summed and the sum (with shift/reversal)
    if is_discrete:
        ax.stem(t1_use[:min_len], s1_use[:min_len], linefmt=color_processed, markerfmt="o", basefmt=" ", label="Signal 1")
        ax.stem(t2_use[:min_len], s2_use[:min_len], linefmt=color_signal2, markerfmt="o", basefmt=" ", label="Signal 2")
        ax.stem(t_sum_final, s_sum_final, linefmt=color_sum, markerfmt="o", basefmt=" ", label="Sum")
    else:
        ax.plot(t1_use[:min_len], s1_use[:min_len], label="Signal 1", color=color_processed, linestyle="--", linewidth=2)
        ax.plot(t2_use[:min_len], s2_use[:min_len], label="Signal 2", color=color_signal2, linestyle="--", linewidth=2)
        ax.plot(t_sum_final, s_sum_final, label="Sum", color=color_sum, linewidth=2)
elif menu_operation == "Signal Multiplication" and t_mul is not None and s_mul is not None:
    # Show only the two signals being multiplied and the product (with shift/reversal)
    if is_discrete:
        ax.stem(t1_use[:min_len], s1_use[:min_len], linefmt=color_processed, markerfmt="o", basefmt=" ", label="Signal 1")
        ax.stem(t2_use[:min_len], s2_use[:min_len], linefmt=color_signal2, markerfmt="o", basefmt=" ", label="Signal 2")
        ax.stem(t_mul_final, s_mul_final, linefmt=color_product, markerfmt="o", basefmt=" ", label="Product")
    else:
        ax.plot(t1_use[:min_len], s1_use[:min_len], label="Signal 1", color=color_processed, linestyle="--", linewidth=2)
        ax.plot(t2_use[:min_len], s2_use[:min_len], label="Signal 2", color=color_signal2, linestyle="--", linewidth=2)
        ax.plot(t_mul_final, s_mul_final, label="Product", color=color_product, linewidth=2)
elif menu_operation == "Time Reversal" and t_rev is not None and s_rev is not None:
    # Show only the reversed signal
    if is_discrete:
        ax.stem(t_rev, s_rev, linefmt=color_reversed, markerfmt="o", basefmt=" ", label="Reversed")
    else:
        ax.plot(t_rev, s_rev, label="Reversed", color=color_reversed, linewidth=2)
elif menu_operation == "None":
    # Show only original and processed (use reversed if checkbox is checked)
    t_display_input = t_input_rev if reverse_signal1 else t_input
    s_display_input = s_input_rev if reverse_signal1 else s_input
    t_display_processed = t_processed_rev if reverse_signal1 else t_processed
    s_display_processed = s_processed_rev if reverse_signal1 else s_processed
    
    if is_discrete:
        ax.stem(t_display_input, s_display_input, linefmt=color_original, markerfmt="o", basefmt=" ", label="Original")
        ax.stem(t_display_processed, s_display_processed, linefmt=color_processed, markerfmt="o", basefmt=" ", label="Processed")
    else:
        ax.plot(t_display_input, s_display_input, label="Original", color=color_original, linestyle="--", linewidth=2)
        ax.plot(t_display_processed, s_display_processed, label="Processed", color=color_processed, linewidth=2)

ax.legend(facecolor=F1_PANEL, labelcolor=F1_LABEL, edgecolor=F1_ACCENT)
ax.grid(True, which='major', linestyle='-', color=F1_SEPARATOR, alpha=0.5)
ax.grid(True, which='minor', linestyle=':', color=F1_SEPARATOR, alpha=0.3)
ax.minorticks_on()
ax.set_xlabel("Time (t)", color=F1_LABEL)
ax.set_ylabel("Amplitude", color=F1_LABEL)


# --- Dynamic axes calculation ---
def get_dynamic_limits(*signals, margin_ratio=0.05):
    all_x = np.concatenate([s[0] for s in signals if s[0] is not None and s[1] is not None])
    all_y = np.concatenate([s[1] for s in signals if s[0] is not None and s[1] is not None])
    if all_x.size == 0 or all_y.size == 0:
        return [-2, 2], [-1, 1]
    x_min, x_max = np.min(all_x), np.max(all_x)
    y_min, y_max = np.min(all_y), np.max(all_y)
    x_margin = (x_max - x_min) * margin_ratio if x_max > x_min else 0.5
    y_margin = (y_max - y_min) * margin_ratio if y_max > y_min else 0.5
    return [x_min - x_margin, x_max + x_margin], [y_min - y_margin, y_max + y_margin]

# --- Dynamic x-axis calculation ---
def get_dynamic_xlim(*signals, margin_ratio=0.05):
    all_x = np.concatenate([s[0] for s in signals if s[0] is not None and s[1] is not None])
    if all_x.size == 0:
        return [0, 1]
    x_min, x_max = np.min(all_x), np.max(all_x)
    x_margin = (x_max - x_min) * margin_ratio if x_max > x_min else 0.5
    return [x_min - x_margin, x_max + x_margin]

# Calculate dynamic xlim for the current operation
if menu_operation == "Signal Addition" and t_sum is not None and s_sum is not None:
    dyn_xlim = get_dynamic_xlim((t1_use[:min_len], s1_use[:min_len]), (t2_use[:min_len], s2_use[:min_len]), (t_sum_final, s_sum_final))
elif menu_operation == "Signal Multiplication" and t_mul is not None and s_mul is not None:
    dyn_xlim = get_dynamic_xlim((t1_use[:min_len], s1_use[:min_len]), (t2_use[:min_len], s2_use[:min_len]), (t_mul_final, s_mul_final))
elif menu_operation == "Time Reversal" and 't_rev' in locals() and t_rev is not None and s_rev is not None:
    dyn_xlim = get_dynamic_xlim((t_rev, s_rev))
elif menu_operation == "None":
    # Use the same display variables as plotting
    t_display_input = t_input_rev if reverse_signal1 else t_input
    s_display_input = s_input_rev if reverse_signal1 else s_input
    t_display_processed = t_processed_rev if reverse_signal1 else t_processed
    s_display_processed = s_processed_rev if reverse_signal1 else s_processed
    dyn_xlim = get_dynamic_xlim((t_display_input, s_display_input), (t_display_processed, s_display_processed))
else:
    dyn_xlim = list(ax.get_xlim())

ax.tick_params(colors=F1_LABEL)
fig.tight_layout()

# --- Zoom and Reset Zoom controls ---
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    zoom_in = st.button("Zoom In")
with col2:
    zoom_out = st.button("Zoom Out")
with col3:
    reset_zoom = st.button("Reset Zoom")
with col4:
    show_all_graphs = st.button("Show All Graphs")
with col5:
    show_theory = st.button("📚 Theory")

# --- Only keep Reset Plot button ---


# --- Only y-axis is dynamic, x-axis is always [0, 1] ---
    # ...existing code...
if menu_operation == "Signal Addition" and t_sum is not None and s_sum is not None:
    _, dyn_ylim = get_dynamic_limits((t1_use[:min_len], s1_use[:min_len]), (t2_use[:min_len], s2_use[:min_len]), (t_sum, s_sum))
elif menu_operation == "Signal Multiplication" and t_mul is not None and s_mul is not None:
    _, dyn_ylim = get_dynamic_limits((t1_use[:min_len], s1_use[:min_len]), (t2_use[:min_len], s2_use[:min_len]), (t_mul, s_mul))
elif menu_operation == "Time Reversal" and 't_rev' in locals() and t_rev is not None and s_rev is not None:
    _, dyn_ylim = get_dynamic_limits((t_rev, s_rev))
elif menu_operation == "None":
    # Use the same display variables as plotting
    t_display_input = t_input_rev if reverse_signal1 else t_input
    s_display_input = s_input_rev if reverse_signal1 else s_input
    t_display_processed = t_processed_rev if reverse_signal1 else t_processed
    s_display_processed = s_processed_rev if reverse_signal1 else s_processed
    _, dyn_ylim = get_dynamic_limits((t_display_input, s_display_input), (t_display_processed, s_display_processed))
else:
    dyn_ylim = [ax.get_ylim()[0], ax.get_ylim()[1]]



# Set or reset ylim based on dynamic calculation
if "ylim" not in st.session_state or reset_zoom:
    st.session_state.ylim = dyn_ylim

# Zoom controls (only for y-axis)
if zoom_in:
    ymid = sum(st.session_state.ylim) / 2
    yspan = (st.session_state.ylim[1] - st.session_state.ylim[0]) / 4
    st.session_state.ylim = [ymid - yspan, ymid + yspan]
if zoom_out:
    ymid = sum(st.session_state.ylim) / 2
    yspan = (st.session_state.ylim[1] - st.session_state.ylim[0])
    st.session_state.ylim = [ymid - yspan, ymid + yspan]

ax.set_xlim(dyn_xlim)
ax.set_ylim(st.session_state.ylim)
fig.tight_layout()
st.pyplot(fig, use_container_width=True)

# --- Show All Graphs functionality ---
if show_all_graphs:
    st.markdown("### 📊 All Graphs View")
    
    # Create figure with subplots
    fig_all, axes = plt.subplots(2, 2, figsize=(15, 10), facecolor=F1_BG)
    fig_all.suptitle("Complete Signal Analysis", fontsize=16, color=F1_LABEL, y=0.95)
    
    # Flatten axes for easier indexing
    axes = axes.flatten()
    
    # Plot 1: Original Input Signal
    ax1 = axes[0]
    ax1.set_facecolor(F1_BG)
    if is_discrete:
        ax1.stem(t_input, s_input, linefmt=color_original, markerfmt="o", basefmt=" ", label="Original Signal")
    else:
        ax1.plot(t_input, s_input, label="Original Signal", color=color_original, linewidth=2)
    ax1.set_title("Original Input Signal", color=F1_LABEL, fontsize=12)
    ax1.set_xlabel("Time (t)", color=F1_LABEL)
    ax1.set_ylabel("Amplitude", color=F1_LABEL)
    ax1.grid(True, alpha=0.3, color=F1_SEPARATOR)
    ax1.tick_params(colors=F1_LABEL)
    ax1.legend(facecolor=F1_PANEL, labelcolor=F1_LABEL, edgecolor=F1_ACCENT)
    
    # Plot 2: Processed Signal
    ax2 = axes[1]
    ax2.set_facecolor(F1_BG)
    if is_discrete:
        ax2.stem(t_processed, s_processed, linefmt=color_processed, markerfmt="o", basefmt=" ", label="Processed Signal")
    else:
        ax2.plot(t_processed, s_processed, label="Processed Signal", color=color_processed, linewidth=2)
    ax2.set_title("Processed Signal", color=F1_LABEL, fontsize=12)
    ax2.set_xlabel("Time (t)", color=F1_LABEL)
    ax2.set_ylabel("Amplitude", color=F1_LABEL)
    ax2.grid(True, alpha=0.3, color=F1_SEPARATOR)
    ax2.tick_params(colors=F1_LABEL)
    ax2.legend(facecolor=F1_PANEL, labelcolor=F1_LABEL, edgecolor=F1_ACCENT)
    
    # Plot 3: Time Reversed Signal (if applicable)
    ax3 = axes[2]
    ax3.set_facecolor(F1_BG)
    if reverse_signal1 and t_input_rev is not None and s_input_rev is not None:
        if is_discrete:
            ax3.stem(t_input_rev, s_input_rev, linefmt=color_reversed, markerfmt="o", basefmt=" ", label="Time Reversed")
        else:
            ax3.plot(t_input_rev, s_input_rev, label="Time Reversed", color=color_reversed, linewidth=2)
        ax3.set_title("Time Reversed Signal", color=F1_LABEL, fontsize=12)
    else:
        ax3.text(0.5, 0.5, "No Reversal Applied", ha='center', va='center', transform=ax3.transAxes, 
                color=F1_LABEL, fontsize=12, alpha=0.6)
        ax3.set_title("Time Reversed Signal", color=F1_LABEL, fontsize=12)
    ax3.set_xlabel("Time (t)", color=F1_LABEL)
    ax3.set_ylabel("Amplitude", color=F1_LABEL)
    ax3.grid(True, alpha=0.3, color=F1_SEPARATOR)
    ax3.tick_params(colors=F1_LABEL)
    if reverse_signal1:
        ax3.legend(facecolor=F1_PANEL, labelcolor=F1_LABEL, edgecolor=F1_ACCENT)
    
    # Plot 4: Operation Result (if applicable)
    ax4 = axes[3]
    ax4.set_facecolor(F1_BG)
    if menu_operation == "Signal Addition" and t_sum is not None and s_sum is not None:
        if is_discrete:
            ax4.stem(t_sum_final, s_sum_final, linefmt=color_sum, markerfmt="o", basefmt=" ", label="Sum Result")
        else:
            ax4.plot(t_sum_final, s_sum_final, label="Sum Result", color=color_sum, linewidth=2)
        ax4.set_title("Signal Addition Result", color=F1_LABEL, fontsize=12)
        ax4.legend(facecolor=F1_PANEL, labelcolor=F1_LABEL, edgecolor=F1_ACCENT)
    elif menu_operation == "Signal Multiplication" and t_mul is not None and s_mul is not None:
        if is_discrete:
            ax4.stem(t_mul_final, s_mul_final, linefmt=color_product, markerfmt="o", basefmt=" ", label="Multiplication Result")
        else:
            ax4.plot(t_mul_final, s_mul_final, label="Multiplication Result", color=color_product, linewidth=2)
        ax4.set_title("Signal Multiplication Result", color=F1_LABEL, fontsize=12)
        ax4.legend(facecolor=F1_PANEL, labelcolor=F1_LABEL, edgecolor=F1_ACCENT)
    elif menu_operation == "Time Reversal" and 't_rev' in locals() and t_rev is not None and s_rev is not None:
        if is_discrete:
            ax4.stem(t_rev, s_rev, linefmt=color_reversed, markerfmt="o", basefmt=" ", label="Reversal Result")
        else:
            ax4.plot(t_rev, s_rev, label="Reversal Result", color=color_reversed, linewidth=2)
        ax4.set_title("Time Reversal Result", color=F1_LABEL, fontsize=12)
        ax4.legend(facecolor=F1_PANEL, labelcolor=F1_LABEL, edgecolor=F1_ACCENT)
    else:
        ax4.text(0.5, 0.5, "No Operation Selected", ha='center', va='center', transform=ax4.transAxes, 
                color=F1_LABEL, fontsize=12, alpha=0.6)
        ax4.set_title("Operation Result", color=F1_LABEL, fontsize=12)
    ax4.set_xlabel("Time (t)", color=F1_LABEL)
    ax4.set_ylabel("Amplitude", color=F1_LABEL)
    ax4.grid(True, alpha=0.3, color=F1_SEPARATOR)
    ax4.tick_params(colors=F1_LABEL)
    
    plt.tight_layout()
    st.pyplot(fig_all, use_container_width=True)
    
    # Add save option for all graphs
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("💾 Save All Graphs", type="secondary", key="save_all"):
            # Create buffer to save plot
            buffer_all = io.BytesIO()
            fig_all.savefig(buffer_all, format='png', dpi=300, bbox_inches='tight', 
                           facecolor=F1_BG, edgecolor='none')
            buffer_all.seek(0)
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename_all = f"wavevision_all_graphs_{timestamp}.png"
            
            # Provide download
            st.download_button(
                label="📁 Download All Graphs PNG",
                data=buffer_all.getvalue(),
                file_name=filename_all,
                mime="image/png",
                key="download_all"
            )

# --- Theory Display functionality ---
if show_theory:
    st.markdown("### 📚 Signal Processing Theory")
    
    # Create tabs for different theory topics
    tab1, tab2 = st.tabs(["🔄 Time Shifting", "🪞 Time Folding (Reversal)"])
    
    with tab1:
        st.markdown("""
        #### Time Shifting Theory
        
        **Definition:**
        Time shifting is a fundamental operation in signal processing where a signal is displaced along the time axis.
        
        **Mathematical Representation:**
        If we have a signal `x(t)`, then the time-shifted version is:
        ```
        y(t) = x(t - t₀)
        ```
        where `t₀` is the time shift parameter.
        
        **Key Properties:**
        - **Positive shift (t₀ > 0)**: Signal is delayed (moves to the right)
        - **Negative shift (t₀ < 0)**: Signal is advanced (moves to the left)
        - **Zero shift (t₀ = 0)**: No change in signal
        
        **Physical Interpretation:**
        - **Delay**: Sound reaching your ear after an echo
        - **Advance**: Predictive systems or causality violations in theoretical analysis
        
        **Applications:**
        - **Echo cancellation** in telecommunications
        - **Synchronization** of multiple signals
        - **Delay compensation** in audio systems
        - **Digital filters** and signal alignment
        
        **Example:**
        If `x(t) = sin(2πt)` and `t₀ = 0.25`, then:
        `y(t) = sin(2π(t - 0.25)) = sin(2πt - π/2) = -cos(2πt)`
        """)
        
        # Add visual explanation
        st.info("💡 **Tip**: Use the Time Shift parameter in the sidebar to see this effect in real-time!")
    
    with tab2:
        st.markdown("""
        #### Time Folding (Time Reversal) Theory
        
        **Definition:**
        Time folding, also called time reversal, is an operation that reflects a signal about the time axis (t = 0).
        
        **Mathematical Representation:**
        If we have a signal `x(t)`, then the time-folded version is:
        ```
        y(t) = x(-t)
        ```
        
        **Key Properties:**
        - The signal is **mirrored** about the vertical axis (t = 0)
        - **Even signals**: `x(t) = x(-t)` → No change when folded
        - **Odd signals**: `x(t) = -x(-t)` → Sign inversion when folded
        - **Neither even nor odd**: Creates a reflected version
        
        **Step-by-Step Process:**
        1. Take each point at time `t`
        2. Move it to position `-t`
        3. Keep the same amplitude value
        
        **Physical Interpretation:**
        - **Audio**: Playing a recording backwards
        - **Video**: Reverse motion playback
        - **Radar**: Time-reversed pulse for matched filtering
        
        **Applications:**
        - **Matched filtering** in radar and communications
        - **Convolution** operations (one signal is often time-reversed)
        - **System analysis** and impulse response testing
        - **Audio effects** and music production
        - **Medical imaging** (ultrasound processing)
        
        **Example:**
        If `x(t) = u(t)` (unit step function), then:
        `y(t) = x(-t) = u(-t)` (unit step function flipped about t=0)
        
        **Combined Operations:**
        You can combine time shifting and folding:
        ```
        y(t) = x(-(t - t₀)) = x(-t + t₀)
        ```
        This first shifts, then folds the signal.
        """)
        
        # Add visual explanation
        st.info("💡 **Tip**: Enable 'Time Reverse Signal 1' checkbox to see this effect on your signal!")
        
        # Add a note about the implementation
        st.warning("🔬 **Technical Note**: In discrete-time signals, time reversal is implemented by reversing the order of samples while maintaining the time spacing.")

# --- Save Plot Option ---
col1, col2 = st.columns([1, 4])
with col1:
    if st.button("💾 Save Plot", type="secondary"):
        # Create buffer to save plot
        buffer = io.BytesIO()
        fig.savefig(buffer, format='png', dpi=300, bbox_inches='tight', 
                   facecolor=F1_BG, edgecolor='none')
        buffer.seek(0)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"wavevision_plot_{timestamp}.png"
        
        # Provide download
        st.download_button(
            label="📁 Download PNG",
            data=buffer.getvalue(),
            file_name=filename,
            mime="image/png"
        )

# --- Signal Information Display ---
st.markdown(
    f"""
    <div style="display: flex; gap: 12px; margin-top: 2em; margin-bottom: 2em; justify-content: center; background: #181818; border-radius: 12px; box-shadow: 0 2px 12px #0002; padding: 20px; flex-wrap: wrap;">
        <div style='min-width:160px;padding:10px 14px;border-radius:8px;background:#232323;color:#f4f4f4;border:2px solid #e10600;'>
            <b>Signal 1 (Original)</b><br>
            Type: <code>{sig_type}</code><br>
            Amplitude: <code>{amp:.2f}</code><br>
            Frequency: <code>{freq:.2f}</code><br>
            Time Shift: <code>{shift_param:.2f}</code><br>
            Amplitude Scaling: <code>{amplitude_scaling_param:.2f}</code><br>
            Time Scaling: <code>{scaling_param:.2f}</code>
        </div>
        <div style='min-width:160px;padding:10px 14px;border-radius:8px;background:#232323;color:#f4f4f4;border:2px solid #00e1d2;'>
            <b>Signal 1 (Processed)</b><br>
            Type: <code>{sig_type}</code><br>
            Effective Amplitude: <code>{amp * amplitude_scaling_param:.2f}</code><br>
            Effective Frequency: <code>{freq / scaling_param:.2f}</code><br>
            Total Time Shift: <code>{shift_param:.2f}</code><br>
            Time Reversed: <code>{'Yes' if reverse_signal1 else 'No'}</code><br>
            Range: <code>[{np.min(t_processed):.2f}, {np.max(t_processed):.2f}]</code>
        </div>
        <div style='min-width:160px;padding:10px 14px;border-radius:8px;background:#232323;color:#f4f4f4;border:2px solid #f7c873;'>
            <b>Signal 2 {'(Original)' if menu_operation in ['Signal Addition', 'Signal Multiplication'] else ''}</b><br>
            Type: <code>{sig2_type if menu_operation in ['Signal Addition', 'Signal Multiplication'] else '-'}</code><br>
            Amplitude: <code>{f"{amp2:.2f}" if menu_operation in ['Signal Addition', 'Signal Multiplication'] else '-'}</code><br>
            Frequency: <code>{f"{freq2:.2f}" if menu_operation in ['Signal Addition', 'Signal Multiplication'] else '-'}</code><br>
            Time Shift: <code>{f"{shift_param2:.2f}" if menu_operation in ['Signal Addition', 'Signal Multiplication'] else '-'}</code><br>
            Amplitude Scaling: <code>{f"{amplitude_scaling_param2:.2f}" if menu_operation in ['Signal Addition', 'Signal Multiplication'] else '-'}</code><br>
            Time Scaling: <code>{f"{scaling_param2:.2f}" if menu_operation in ['Signal Addition', 'Signal Multiplication'] else '-'}</code>
        </div>
        {f'''<div style='min-width:160px;padding:10px 14px;border-radius:8px;background:#232323;color:#f4f4f4;border:2px solid #f7c873;'>
            <b>Signal 2 (Processed)</b><br>
            Type: <code>{sig2_type}</code><br>
            Effective Amplitude: <code>{amp2 * amplitude_scaling_param2:.2f}</code><br>
            Effective Frequency: <code>{freq2 / scaling_param2:.2f}</code><br>
            Total Time Shift: <code>{shift_param2:.2f}</code><br>
            Time Reversed: <code>No</code><br>
            Range: <code>[{np.min(t2_processed):.2f}, {np.max(t2_processed):.2f}]</code>
        </div>''' if menu_operation in ['Signal Addition', 'Signal Multiplication'] and t2_processed is not None else ''}
        <div style='min-width:140px;padding:10px 14px;border-radius:8px;background:#232323;color:#f4f4f4;border:2px solid #6a7fdb;'>
            <b>Operation</b><br>
            Mode: <code>{menu_operation}</code><br>
            Graph: <code>{'Discrete' if is_discrete else 'Continuous'}</code>
            {'<br>Result Shift: <code>' + f"{result_shift:.2f}" + '</code>' if menu_operation in ['Signal Addition', 'Signal Multiplication'] and result_shift != 0 else ''}
            {'<br>Result Reversal: <code>' + ('Yes' if result_reverse else 'No') + '</code>' if menu_operation in ['Signal Addition', 'Signal Multiplication'] else ''}
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# --- Dynamic x-axis calculation (like y-axis) ---
def get_dynamic_xlim(*signals, margin_ratio=0.05):
    all_x = np.concatenate([s[0] for s in signals if s[0] is not None and s[1] is not None])
    if all_x.size == 0:
        return [0, 1]
    x_min, x_max = np.min(all_x), np.max(all_x)
    x_margin = (x_max - x_min) * margin_ratio if x_max > x_min else 0.5
    return [x_min - x_margin, x_max + x_margin]

# Calculate dynamic xlim for the current operation
if menu_operation == "Signal Addition" and t_sum is not None and s_sum is not None:
    dyn_xlim = get_dynamic_xlim((t1_use[:min_len], s1_use[:min_len]), (t2_use[:min_len], s2_use[:min_len]), (t_sum, s_sum))
elif menu_operation == "Signal Multiplication" and t_mul is not None and s_mul is not None:
    dyn_xlim = get_dynamic_xlim((t1_use[:min_len], s1_use[:min_len]), (t2_use[:min_len], s2_use[:min_len]), (t_mul, s_mul))
elif menu_operation == "Time Reversal" and 't_rev' in locals() and t_rev is not None and s_rev is not None:
    dyn_xlim = get_dynamic_xlim((t_rev, s_rev))
elif menu_operation == "None":
    dyn_xlim = get_dynamic_xlim((t_input, s_input), (t_processed, s_processed))
else:
    dyn_xlim = list(ax.get_xlim())


