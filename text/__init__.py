from text.uyghur import symbols, text_to_sequence, cleaned_text_to_sequence, sequence_to_text

def _clean_text(text, cleaner_names):
    from text.uyghur import uyghur_cleaners
    return uyghur_cleaners(text)
