def explain_plagiarism(similarity, level):
    if similarity > 85:
        return (
            "Very high similarity detected. The code structure, logic flow, and implementation "
            "are nearly identical. This strongly suggests direct copying with minimal modification."
        )

    elif similarity > 65:
        return (
            "High similarity found. Core logic and structure are very similar, but minor changes such "
            "as variable renaming or formatting differences were applied. Likely plagiarism."
        )

    elif similarity > 40:
        return (
            "Moderate similarity detected. Some logical blocks match, but there are noticeable differences. "
            "This may be influenced by common algorithm usage."
        )

    elif similarity > 20:
        return (
            "Low similarity. Some small overlapping patterns exist, but overall implementations differ."
        )

    else:
        return (
            "Very low similarity. The two files appear to be independently written solutions."
        )
