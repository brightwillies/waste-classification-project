RECYCLING_INSTRUCTIONS = {
    "cardboard": "Flatten and recycle in the cardboard bin. Ensure it is clean and dry.",
    "glass": "Rinse and place in the glass recycling bin.",
    "metal": "Clean and recycle in the metal bin.",
    "paper": "Keep clean and dry before recycling.",
    "plastic": "Rinse and recycle according to local guidelines.",
    "trash": "Dispose of this item in the general waste bin."
}

def get_recycling_instruction(waste_class: str) -> str:
    return RECYCLING_INSTRUCTIONS.get(
        waste_class,
        "No recycling guidance available."
    )
