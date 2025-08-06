import os
import textwrap
import langextract as lx
from langextract.inference import OpenAILanguageModel

# --- 1. Check for API Key ---
# Before running, ensure you have set the DEEPSEEK_API_KEY environment variable.
api_key = os.environ.get('DEEPSEEK_API_KEY')
if not api_key:
    print("Error: DEEPSEEK_API_KEY environment variable not set.")
    print("Please set it before running the script:")
    print("  (on Windows) set DEEPSEEK_API_KEY=your_api_key_here")
    print("  (on Linux/macOS) export DEEPSEEK_API_KEY='your_api_key_here'")
    exit()

# --- 2. Define Extraction Task (copied from README.md) ---
# Define the prompt and extraction rules
prompt = textwrap.dedent("""\
    Extract characters, emotions, and relationships in order of appearance.
    Use exact text for extractions. Do not paraphrase or overlap entities.
    Provide meaningful attributes for each entity to add context.""")

# Provide a high-quality example to guide the model
examples = [
    lx.data.ExampleData(
        text="ROMEO. But soft! What light through yonder window breaks? It is the east, and Juliet is the sun.",
        extractions=[
            lx.data.Extraction(
                extraction_class="character",
                extraction_text="ROMEO",
                attributes={"emotional_state": "wonder"}
            ),
            lx.data.Extraction(
                extraction_class="emotion",
                extraction_text="But soft!",
                attributes={"feeling": "gentle awe"}
            ),
            lx.data.Extraction(
                extraction_class="relationship",
                extraction_text="Juliet is the sun",
                attributes={"type": "metaphor"}
            ),
        ]
    )
]

# The input text to be processed
input_text = "Lady Juliet gazed longingly at the stars, her heart aching for Romeo"

print("Starting extraction with DeepSeek model...")

# --- 3. Run Extraction with DeepSeek ---
result = lx.extract(
    text_or_documents=input_text,
    prompt_description=prompt,
    examples=examples,
    # Specify the language model type as OpenAILanguageModel
    language_model_type=OpenAILanguageModel,
    # Set the model_id to a DeepSeek model
    model_id="deepseek-chat",
    # Provide the API key from the environment variable
    api_key=api_key,
    # Crucial: Set the base_url to DeepSeek's API endpoint
    language_model_params={
        "base_url": "https://api.deepseek.com/v1"
    },
    # As recommended in the README for OpenAI-compatible models
    fence_output=True,
    use_schema_constraints=False
)

print("Extraction complete.")

# --- 4. Save and Visualize Results ---
output_dir = "test_output"
output_filename = "deepseek_extraction_results.jsonl"
viz_filename = "deepseek_visualization.html"

# Create output directory if it doesn't exist
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# Save the results to a JSONL file
lx.io.save_annotated_documents([result], output_name=output_filename, output_dir=output_dir)
print(f"Results saved to {os.path.join(output_dir, output_filename)}")

# Generate the visualization from the file
html_content = lx.visualize(os.path.join(output_dir, output_filename))
with open(os.path.join(output_dir, viz_filename), "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"Visualization saved to {os.path.join(output_dir, viz_filename)}")
print("\nScript finished successfully.")
