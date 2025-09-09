# Hudson River School Style LoRA for FLUX.1-dev

This repository contains the complete source code, curated data captions, and methodology for training a style LoRA based on the 19th-century Hudson River School of art. The LoRA is optimized for the `FLUX.1-dev`.

The goal of this project was to create a flexible artistic tool that captures the unique qualities of the style: its luminous, hazy light; its sense of epic scale and atmosphere; and its deep, spiritual connection to the landscape.

<p align="center">
  <img src="gallery/futuristic_city.png" width="600">
</p>

*An example of the LoRA, applying the 19th-century style to a futuristic subject.*

## How to Use This LoRA

The final LoRA file is publicly available on **[Hugging Face at joshuachin/flux-hudson-river-school-style-lora](https://huggingface.co/joshuachin/flux-hudson-river-school-style-lora)**.

*   **Trigger Word:** `hrs_style`
*   **Recommended Strength:** `1.2` to `1.5` for a strong stylistic effect.
    *   For subjects similar to the training data (landscapes, pastoral scenes), a lower strength of **1.0 - 1.2** works well.
    *   For "out-of-distribution" subjects (sci-fi, portraits, futuristic cities), a higher strength of **1.3 - 1.5** is needed to ensure the style is applied strongly and overcomes the base model's default aesthetic.

### Gallery

| Pastoral Valley (Strength 1.0) | Drink (Strength 1.5) |
| :---: | :---: |
| <img src="gallery/valley.png" width="400">  | <img src="gallery/drink.png" width="400"> |

## Reproducing the Training

This repository is structured to allow for the full reproduction of the training process.

**1. Clone the Repository**
First, clone this repository. Note that it uses a git submodule to include the NGA's open data project.

```bash
git clone git@github.com:Joshua-Chin/hudson-river-school-style-lora.git
cd hudson-river-school-style-lora
```

**2. Initialize the Submodule**
After cloning, you must initialize and update the `opendata` submodule. This will pull down the CSV files from the NGA repository that the download script depends on.

```bash
git submodule update --init --recursive
```

**3. Set Up the Environment**
Create a Python virtual environment and install the required dependencies.

```bash
python -m venv venv
source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
pip install -r requirements.txt
```

**4. Download and Prepare Data**
Run the download scripts to fetch the images. The scripts will download the NGA images based on the `opendata` submodule and the curated list of standout works.

```bash
python scripts/download_nga.py
python scripts/download_special.py
```
This will create the `images/` folders. The corresponding captions are already included in this repository in the `captions/` folder.

**5. Run the Training**
The exact configuration used for the final training run is saved in `training_runs/1/config.yaml`. This can be used with the [ostris/ai-toolkit](https://github.com/ostris/ai-toolkit) to launch the training job. To create the dataset, copy the contents of the `images/` and `captions/` folders into a `datasets/` sub-folder. The LoRA on Hugging Face was trained on a RTX 5090.

## Methodology

This LoRA was trained on a curated dataset of 37 high-resolution paintings. The process involved:
-   **Data Sourcing:** Programmatically selecting works by key Hudson River School artists from the National Gallery of Art's Open Data project.
-   **Curation:** Supplementing the dataset with iconic masterpieces of the movement, such as Cole's *The Oxbow* and Church's *The Heart of the Andes*, sourced from WikiMedia Commons.
-   **Captioning:** Using the NGA's professional curatorial and visual descriptions as a foundation for the captions, providing the model with rich thematic and compositional context.

## License

This project and the accompanying LoRA are licensed under the **Apache 2.0 License**. Please see the `LICENSE` file for details.

Users are responsible for ensuring their use of the LoRA complies with the license of the base model they choose to use it with.

## Acknowledgements
-   The **[National Gallery of Art](https://www.nga.gov/)** for their incredible Open Data project.
-   The **[Wikimedia Foundation](https://commons.wikimedia.org/wiki/Main_Page/)** for providing addition key images.
-   **[Black Forest Labs](https://bfl.ai/)** for the powerful FLUX models.
-   **[Ostris](https://github.com/ostris/ai-toolkit)** for the `ai-toolkit` used for training.