import os
import re
import shapefile as pyshp

def get_interactive_folder(base_path, folder_type="Standard"):
    """
    Guida l'utente nella navigazione interattiva delle cartelle 
    partendo da un percorso di base.
    """
    current_path = base_path
    print(f"\n=========================================")
    print(f" Selezione Cartella per i file di: {folder_type.upper()}")
    print(f"=========================================")
    
    while True:
        try:
            if not os.path.exists(current_path) or not os.path.isdir(current_path):
                print(f"Errore: Il percorso '{current_path}' non esiste. Ritorno al livello precedente.")
                current_path = os.path.dirname(current_path)
                if not current_path:
                    current_path = base_path
                continue

            # Elenca solo le sotto-cartelle
            all_items = os.listdir(current_path)
            directories = sorted([item for item in all_items if os.path.isdir(os.path.join(current_path, item))])

            print(f"\nPath Corrente: {current_path}")
            if not directories:
                print("--- Nessuna sotto-cartella trovata qui ---")

            for i, dir_name in enumerate(directories):
                print(f"{i+1}. {dir_name}")

            print("\nOpzioni: '..' (Su di un livello) | 'ok' (Conferma cartella corrente) | 'exit' (Esci)")
            user_input = input("Scegli un'opzione o il numero della cartella: ").strip()

            if user_input.lower() == 'exit':
                print("Uscita dalla selezione cartella.")
                return None
            elif user_input.lower() == 'ok':
                print(f"-> Cartella {folder_type} selezionata: {current_path}")
                return current_path
            elif user_input == '..':
                current_path = os.path.dirname(current_path)
            else:
                try:
                    choice_index = int(user_input) - 1
                    if 0 <= choice_index < len(directories):
                        current_path = os.path.join(current_path, directories[choice_index])
                    else:
                        print("Numero non valido. Riprova.")
                except ValueError:
                    print("Input non valido. Inserisci un numero, '..' o 'ok'.")

        except Exception as e:
            print(f"Si è verificato un errore durante la navigazione: {e}")
            return None

# --- CORE LOGIC ---
if __name__ == "__main__":
    # Imposta la cartella di lavoro corrente come punto di partenza locale
    BASE_DIR = os.getcwd()
    print(f"Esecuzione dello script in locale.")
    print(f"Directory di partenza predefinita: {BASE_DIR}\n")
    
    # 1. Selezione Cartella Standard
    standard_shapefile_folder = get_interactive_folder(BASE_DIR, "Standard")
    
    if standard_shapefile_folder:
        # 2. Selezione Cartella Input
        input_shapefile_folder = get_interactive_folder(BASE_DIR, "Input")
        
        if input_shapefile_folder:
            print("\n--- Scansione file Standard ---")
            all_files = os.listdir(standard_shapefile_folder)
            shapefile_groups = {}
            
            for filename in all_files:
                if '.' in filename:
                    base_name, ext = os.path.splitext(filename)
                    ext = ext.lower()
                else:
                    continue
                if base_name not in shapefile_groups:
                    shapefile_groups[base_name] = set()
                shapefile_groups[base_name].add(ext)
            
            potential_standard_shapefiles = []
            target_extensions = {'.dbf', '.prj'}
            
            for base_name, extensions_found in shapefile_groups.items():
                if not extensions_found.isdisjoint(target_extensions):
                    potential_standard_shapefiles.append(base_name)
            
            if not potential_standard_shapefiles:
                print("Nessun file standard (.dbf o .prj) trovato nella cartella selezionata.")
                exit()
                
            print(f"File standard individuati: {', '.join(potential_standard_shapefiles)}")
            
            # 3. Caricamento Dati Standard
            loaded_standard_data = {}
            for base_name in potential_standard_shapefiles:
                dbf_fields = None
                prj_content = None
                dbf_filepath = os.path.join(standard_shapefile_folder, f'{base_name}.dbf')
                prj_filepath = os.path.join(standard_shapefile_folder, f'{base_name}.prj')
                
                if os.path.exists(dbf_filepath):
                    try:
                        with pyshp.Reader(dbf_filepath) as sf:
                            dbf_fields = [{'name': f[0], 'type': f[1], 'len': f[2], 'decimal': f[3]} for f in sf.fields[1:]]
                    except Exception as e:
                        print(f"Errore lettura DBF standard {base_name}: {e}")
                
                if os.path.exists(prj_filepath):
                    try:
                        with open(prj_filepath, 'r', encoding='utf-8', errors='ignore') as f:
                            prj_content = f.read()
                    except Exception as e:
                        print(f"Errore lettura PRJ standard {base_name}: {e}")
                
                loaded_standard_data[base_name] = {'dbf_fields': dbf_fields, 'prj_content': prj_content}
            
            # 4. Richiesta Anno per Input
            user_year_input = ''
            while not re.fullmatch(r'\d{2}', user_year_input):
                user_year_input = input("\nInserisci l'anno a due cifre (es. '25') per i file di INPUT: ").strip()
                if not re.fullmatch(r'\d{2}', user_year_input):
                    print("Formato non valido. Inserisci esattamente due cifre digitali.")
            
            # 5. Caricamento Dati Input Mappati (Standardizzato senza eccezioni)
            loaded_input_data_mapped = {}
            for standard_base_name in potential_standard_shapefiles:
                # Rimuove eventuali suffissi temporanei precedenti per isolare il nome core
                core_name = re.sub(r'(_\d{2})(_E32)?$', '', standard_base_name)
                
                # Regola standard applicata a tutti i file
                input_base_name = f"{core_name}_{user_year_input}_E32"
                
                dbf_filepath_input = os.path.join(input_shapefile_folder, f'{input_base_name}.dbf')
                prj_filepath_input = os.path.join(input_shapefile_folder, f'{input_base_name}.prj')
                
                dbf_fields_input = None
                prj_content_input = None
                
                if os.path.exists(dbf_filepath_input):
                    try:
                        with pyshp.Reader(dbf_filepath_input) as sf_input:
                            dbf_fields_input = [{'name': f[0], 'type': f[1], 'len': f[2], 'decimal': f[3]} for f in sf_input.fields[1:]]
                    except Exception as e:
                        print(f"Errore lettura DBF input {input_base_name}: {e}")
                
                if os.path.exists(prj_filepath_input):
                    try:
                        with open(prj_filepath_input, 'r', encoding='utf-8', errors='ignore') as f_input:
                            prj_content_input = f_input.read()
                    except Exception as e:
                        print(f"Errore lettura PRJ input {input_base_name}: {e}")
                
                loaded_input_data_mapped[standard_base_name] = {
                    'input_base_name': input_base_name,
                    'dbf_fields': dbf_fields_input,
                    'prj_content': prj_content_input
                }
            
            # 6. Confronto Dettagliato
            comparison_results = {}
            for standard_base_name, standard_data in loaded_standard_data.items():
                input_data = loaded_input_data_mapped.get(standard_base_name)
                if not input_data:
                    continue
                
                dbf_fields_input = input_data['dbf_fields']
                prj_content_input = input_data['prj_content']
                input_derived_base_name = input_data['input_base_name']
                dbf_fields_standard = standard_data['dbf_fields']
                prj_content_standard = standard_data['prj_content']
                
                differences_dbf = []
                differences_prj = []
                
                # Confronto DBF
                if dbf_fields_input is None and dbf_fields_standard is None:
                    differences_dbf.append("Nessun file DBF caricato sia per Input che per Standard.")
                elif dbf_fields_input is None:
                    differences_dbf.append(f"File DBF di Input ('{input_derived_base_name}.dbf') mancante.")
                elif dbf_fields_standard is None:
                    differences_dbf.append(f"File DBF Standard ('{standard_base_name}.dbf') mancante.")
                else:
                    len_input_dbf = len(dbf_fields_input)
                    len_standard_dbf = len(dbf_fields_standard)
                    
                    if len_input_dbf != len_standard_dbf:
                        differences_dbf.append(f"Il numero dei campi differisce: Input={len_input_dbf}, Standard={len_standard_dbf}")
                    
                    min_len = min(len_input_dbf, len_standard_dbf)
                    for i in range(min_len):
                        input_field = dbf_fields_input[i]
                        standard_field = dbf_fields_standard[i]
                        
                        if input_field['name'] != standard_field['name']:
                            differences_dbf.append(f"Campo alla posizione {i} ha un nome diverso: Input='{input_field['name']}' vs Standard='{standard_field['name']}'")
                        elif input_field != standard_field:
                            differences_dbf.append(f"Proprietà differenti per il campo '{input_field['name']}' alla posizione {i}: Input={input_field} vs Standard={standard_field}")
                    
                    if len_input_dbf > len_standard_dbf:
                        add_fields = [f["name"] for f in dbf_fields_input[min_len:]]
                        differences_dbf.append(f"Campi aggiuntivi presenti SOLO in Input: {', '.join(add_fields)}")
                    if len_standard_dbf > len_input_dbf:
                        add_fields = [f["name"] for f in dbf_fields_standard[min_len:]]
                        differences_dbf.append(f"Campi aggiuntivi presenti SOLO in Standard: {', '.join(add_fields)}")
                
                # Confronto PRJ
                if prj_content_input is None and prj_content_standard is None:
                    differences_prj.append("Nessun file PRJ caricato.")
                elif prj_content_input is None:
                    differences_prj.append(f"File PRJ di Input ('{input_derived_base_name}.prj') mancante.")
                elif prj_content_standard is None:
                    differences_prj.append(f"File PRJ Standard ('{standard_base_name}.prj') mancante.")
                elif prj_content_input != prj_content_standard:
                    differences_prj.append("Il contenuto del file PRJ differisce. Sistemi di riferimento non identici.")
                
                comparison_results[standard_base_name] = {
                    'input_base_name': input_derived_base_name,
                    'dbf_differences': differences_dbf,
                    'prj_differences': differences_prj
                }
            
            # 7. Output di Riepilogo Finale
            print("\n" + "="*50)
            print(" RIEPILOGO FINALE DELLE DIFCONFORMITÀ RISCONTRATE ")
            print("="*50)
            
            total_diffs = 0
            for std_name, res in comparison_results.items():
                print(f"\n[Standard: {std_name}] <-> [Input: {res['input_base_name']}]")
                
                print("  - Differenze Tabelle (DBF):")
                if res['dbf_differences']:
                    for d in res['dbf_differences']:
                        print(f"      * {d}")
                    total_diffs += len(res['dbf_differences'])
                else:
                    print("      * Struttura e ordine dei campi identici.")
                    
                print("  - Differenze Proiezione (PRJ):")
                if res['prj_differences']:
                    for d in res['prj_differences']:
                        print(f"      * {d}")
                    total_diffs += len(res['prj_differences'])
                else:
                    print("      * Sistema di proiezione identico.")
            
            print("\n" + "="*50)
            print(f"Analisi conclusa. Numero totale di difformità trovate: {total_diffs}")
            print("="*50)