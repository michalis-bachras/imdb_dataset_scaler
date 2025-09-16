#!/bin/bash

# Script to clean CSV files by removing rows that violate NOT NULL constraints
# Based on the provided database schema

# Function to clean a CSV file based on NOT NULL column positions
clean_csv() {
    local input_file="$1"
    local null_check_condition="$2"
    local table_name="$3"
    
    if [[ ! -f "$input_file" ]]; then
        echo "Warning: $input_file not found, skipping..."
        return
    fi
    
    echo "Processing $table_name ($input_file)..."
    
    # Count original rows (excluding header)
    original_rows=$(($(wc -l < "$input_file") - 1))
    
    # Create temporary file
    local temp_file=$(mktemp)
    
    # Use awk to filter rows, keeping header and rows that pass null checks
    awk -F',' -v condition="$null_check_condition" '
        BEGIN { OFS="," }
        NR==1 { print; next }  # Always keep header
        {
            # Replace condition placeholder with actual check
            if ('"$null_check_condition"') {
                print
            }
        }
    ' "$input_file" > "$temp_file"
    
    # Count cleaned rows (excluding header)
    cleaned_rows=$(($(wc -l < "$temp_file") - 1))
    removed_rows=$((original_rows - cleaned_rows))
    
    # Replace original file with cleaned version
    mv "$temp_file" "$input_file"
    
    echo "  $table_name: $removed_rows rows removed ($cleaned_rows/$original_rows remaining)"
}

echo "Starting CSV cleaning process..."
echo "Files will be cleaned in place (overwriting originals)"
echo

# Clean each CSV file based on NOT NULL constraints
# Format: clean_csv "input.csv" "condition" "table_name"

# aka_name: person_id (column 2) NOT NULL
clean_csv "aka_name.csv" '$2 != "" && $2 != "NULL"' "aka_name"

# aka_title: movie_id (col 2), kind_id (col 5) NOT NULL  
clean_csv "aka_title.csv" '$2 != "" && $2 != "NULL" && $5 != "" && $5 != "NULL"' "aka_title"

# cast_info: person_id (col 2), movie_id (col 3), role_id (col 7) NOT NULL
clean_csv "cast_info.csv" '$2 != "" && $2 != "NULL" && $3 != "" && $3 != "NULL" && $7 != "" && $7 != "NULL"' "cast_info"

# char_name: name (col 2) NOT NULL
clean_csv "char_name.csv" '$2 != "" && $2 != "NULL"' "char_name"

# comp_cast_type: kind (col 2) NOT NULL
clean_csv "comp_cast_type.csv" '$2 != "" && $2 != "NULL"' "comp_cast_type"

# company_name: name (col 2) NOT NULL
clean_csv "company_name.csv" '$2 != "" && $2 != "NULL"' "company_name"

# company_type: no NOT NULL constraints beyond id (copy as-is)
clean_csv "company_type.csv" '1' "company_type"

# complete_cast: subject_id (col 3), status_id (col 4) NOT NULL
clean_csv "complete_cast.csv" '$3 != "" && $3 != "NULL" && $4 != "" && $4 != "NULL"' "complete_cast"

# info_type: info (col 2) NOT NULL
clean_csv "info_type.csv" '$2 != "" && $2 != "NULL"' "info_type"

# keyword: keyword (col 2) NOT NULL
clean_csv "keyword.csv" '$2 != "" && $2 != "NULL"' "keyword"

# kind_type: no NOT NULL constraints beyond id (copy as-is)
clean_csv "kind_type.csv" '1' "kind_type"

# link_type: link (col 2) NOT NULL
clean_csv "link_type.csv" '$2 != "" && $2 != "NULL"' "link_type"

# movie_companies: movie_id (col 2), company_id (col 3), company_type_id (col 4) NOT NULL
clean_csv "movie_companies.csv" '$2 != "" && $2 != "NULL" && $3 != "" && $3 != "NULL" && $4 != "" && $4 != "NULL"' "movie_companies"

# movie_info: movie_id (col 2), info_type_id (col 3), info (col 4) NOT NULL
clean_csv "movie_info.csv" '$2 != "" && $2 != "NULL" && $3 != "" && $3 != "NULL" && $4 != "" && $4 != "NULL"' "movie_info"

# movie_info_idx: movie_id (col 2), info_type_id (col 3), info (col 4) NOT NULL
clean_csv "movie_info_idx.csv" '$2 != "" && $2 != "NULL" && $3 != "" && $3 != "NULL" && $4 != "" && $4 != "NULL"' "movie_info_idx"

# movie_keyword: movie_id (col 2), keyword_id (col 3) NOT NULL
clean_csv "movie_keyword.csv" '$2 != "" && $2 != "NULL" && $3 != "" && $3 != "NULL"' "movie_keyword"

# movie_link: movie_id (col 2), linked_movie_id (col 3), link_type_id (col 4) NOT NULL
clean_csv "movie_link.csv" '$2 != "" && $2 != "NULL" && $3 != "" && $3 != "NULL" && $4 != "" && $4 != "NULL"' "movie_link"

# name: name (col 2) NOT NULL
clean_csv "name.csv" '$2 != "" && $2 != "NULL"' "name"

# person_info: person_id (col 2), info_type_id (col 3), info (col 4) NOT NULL
clean_csv "person_info.csv" '$2 != "" && $2 != "NULL" && $3 != "" && $3 != "NULL" && $4 != "" && $4 != "NULL"' "person_info"

# role_type: role (col 2) NOT NULL
clean_csv "role_type.csv" '$2 != "" && $2 != "NULL"' "role_type"

# title: title (col 2), kind_id (col 4) NOT NULL
clean_csv "title.csv" '$2 != "" && $2 != "NULL" && $4 != "" && $4 != "NULL"' "title"

echo
echo "CSV cleaning completed!"
echo "All files have been cleaned in place"
echo
echo "You can now import the files using:"
echo "\\copy table_name from 'table_name.csv' delimiter ',' CSV NULL '' ESCAPE '\\' HEADER;"