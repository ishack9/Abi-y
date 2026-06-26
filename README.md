# Dress-generator

A Python tool that randomly combines evening gown attributes from a dataset to generate new dress designs and scores them using GPT-4o-mini.

## Project Structure

```
Dress-generator/
├── abiy-(TR)/
│   ├── main.py          # Generates and scores dress in Turkish
│   ├── scorer.py        # Scoring module (Turkish)
│   └── abiye-data.json  # Dataset of 100 evening gowns
├── abiy-(EN)/
│   ├── main.py         # Generates, translates and scores dress in English
│   ├── scorer.py       # Scoring module (English)
│   └── abiye-data.json  # Same dataset
```

## How It Works

1. Randomly picks 4 attributes from different dresses in the dataset (color \& fabric, cut \& style, embellishments, general look)
2. Combines them into a new unique dress design
3. Scores it using GPT-4o-mini based on beauty, color harmony and trend alignment
4. Saves the result to a file. Designs scoring 9.0+ are logged separately

## Requirements

```
pip install requests deep-translator
```

## Setup

Set your OpenAI API key as an environment variable:

**Windows:**

```
set OPENAI\_API\_KEY=sk-...
```

**Mac/Linux:**

```
export OPENAI\_API\_KEY=sk-...
```

Get your free API key at: https://platform.openai.com/api-keys



## Output Files

|File|Description|
|-|-|
|`Yeni\_Abiye.txt`|Generated dress description (TR)|
|`New\_Dress.txt`|Generated dress description (EN)|
|`kayitlar.txt`|Dresses scoring 9.0+ (TR)|
|`records.txt`|Dresses scoring 9.0+ (EN)|



