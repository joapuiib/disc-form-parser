#!/usr/bin/env python3
import argparse
import yaml
import pandas as pd
from collections import Counter, OrderedDict

def load_form(yaml_path):
    with open(yaml_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def load_answers(csv_path):
    return pd.read_csv(csv_path, sep=";")

def compute_disc_profile(form, answers_df):
    profiles = []

    for _, row in answers_df.iterrows():
        counts = Counter({"D": 0, "I": 0, "S": 0, "C": 0})

        for qid, qdata in form.items():
            title = qdata.get("title")
            if title not in row:
                continue

            answer = str(row[title]).strip()

            if answer == qdata.get("d"):
                counts["D"] += 1
            elif answer == qdata.get("i"):
                counts["I"] += 1
            elif answer == qdata.get("s"):
                counts["S"] += 1
            elif answer == qdata.get("c"):
                counts["C"] += 1

        # ordenar per nombre
        # ordered_counts = OrderedDict(counts.most_common())
        ordered_labels = [dim for dim in counts]

        profiles.append({
            "Nom": row.get("Nom", ""),
            "Correu": row.get("Correu", ""),
            "Perfil": " ".join(ordered_labels),
            "Comptes": dict(counts)
        })

    return profiles


def print_table(profiles):
    # capçalera
    headers = ["Nom", "Correu", "Perfil", "Comptes"]
    widths = {h: max(len(h), max(len(str(p[h])) for p in profiles)) for h in headers}

    # línia capçalera
    header_row = "| " + " | ".join(h.ljust(widths[h]) for h in headers) + " |"
    print(header_row)
    print("-" * len(header_row))

    # files
    for p in profiles:
        row = "| " + " | ".join(str(p[h]).ljust(widths[h]) for h in headers) + " |"
        print(row)


def main():
    parser = argparse.ArgumentParser(
        description="Calcula el perfil DISC a partir d'un formulari YAML i respostes CSV."
    )
    parser.add_argument("form", help="Fitxer YAML amb el formulari DISC")
    parser.add_argument("answers", help="Fitxer CSV amb les respostes dels estudiants")
    parser.add_argument(
        "-o", "--output", help="Fitxer CSV de sortida amb els perfils calculats"
    )

    args = parser.parse_args()

    form = load_form(args.form)
    answers_df = load_answers(args.answers)

    profiles = compute_disc_profile(form, answers_df)
    profiles.sort(key=lambda x: x["Nom"])

    # Mostrar per pantalla
    print_table(profiles)

    # Si es demana CSV de sortida
    if args.output:
        out_df = pd.DataFrame(profiles)
        out_df.to_csv(args.output, index=False, sep=";")
        print(f"\nResultats guardats a {args.output}")

if __name__ == "__main__":
    main()

