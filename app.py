import streamlit as st
from evaluator import load_dataset, evaluate_model
from metrics import calculate_summary
from storage import save_results
import pandas as pd
import requests

st.set_page_config(
    page_title="Aegis",
    layout="wide"
)

if "evaluation_results" not in st.session_state:
    st.session_state.evaluation_results = {}

st.title("Aegis")
st.subheader("LLM Reliability and Benchmarking Engine")

st.write(
    "Evaluate and compare locally hosted language models."
)

st.sidebar.header("Evaluation Settings")



models = st.sidebar.multiselect(
    "Select models",
    ["qwen2.5:0.5b", "qwen2.5:1.5b"],
    default=["qwen2.5:0.5b"]
)

datasets = {
    "Basic Benchmark": "data/benchmark.json",
    "GSM8K Mathematics": "data/gsm8k_benchmark.json"
}

selected_dataset = st.sidebar.selectbox(
    "Select dataset",
    list(datasets.keys())
)

run_button = st.sidebar.button("Run Evaluation")


if run_button:

    if not models:
        st.warning("Please select at least one model.")

    else:
        dataset = load_dataset(datasets[selected_dataset])

        st.session_state.evaluation_results = {}

        
        for model in models:

                try:
                    with st.spinner(f"Evaluating {model}..."):

                        results = evaluate_model(model, dataset)
                        summary = calculate_summary(results)

                        save_results(model, results)

                        st.session_state.evaluation_results[model] = {
                            "results": results,
                            "summary": summary,
                            "dataset": selected_dataset
                        }

                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to Ollama. Make sure Ollama is running.")

                except requests.exceptions.Timeout:
                    st.error(f"Request timed out while evaluating {model}.")

                except requests.exceptions.HTTPError as e:
                    st.error(f"HTTP error while evaluating {model}: {e}")

                except Exception as e:
                    st.error(f"Evaluation failed for {model}: {e}")


comparison = []

for model, record in st.session_state.evaluation_results.items():

    results = record["results"]
    summary = record["summary"]

    st.subheader(model)
    st.caption(f"Evaluated dataset: {record['dataset']}")

    st.metric(
        "Judge-assessed accuracy",
        f"{summary['accuracy']:.2f}%"
    )

    st.metric(
        "Average latency",
        f"{summary['average_latency']:.3f} seconds"
    )

    st.dataframe(pd.json_normalize(results))

    comparison.append({
        "Model": model,
        "Accuracy": summary["accuracy"],
        "Latency": summary["average_latency"]
    })


if comparison:

    st.header("Model Performance Comparison")

    comparison_df = pd.DataFrame(comparison)

    st.subheader("Judge-assessed Accuracy (%)")
    st.bar_chart(comparison_df.set_index("Model")["Accuracy"])

    st.subheader("Average Latency (seconds)")
    st.bar_chart(comparison_df.set_index("Model")["Latency"])