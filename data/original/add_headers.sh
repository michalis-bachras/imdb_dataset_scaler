#!/bin/bash

echo "Adding headers to CSV files using sed..."

# Add headers to each CSV file
sed -i '1i\id,person_id,name,imdb_index,name_pcode_cf,name_pcode_nf,surname_pcode,md5sum' aka_name.csv
echo "✓ aka_name.csv"

sed -i '1i\id,movie_id,title,imdb_index,kind_id,production_year,phonetic_code,episode_of_id,season_nr,episode_nr,note,md5sum' aka_title.csv
echo "✓ aka_title.csv"

sed -i '1i\id,person_id,movie_id,person_role_id,note,nr_order,role_id' cast_info.csv
echo "✓ cast_info.csv"

sed -i '1i\id,name,imdb_index,imdb_id,name_pcode_nf,surname_pcode,md5sum' char_name.csv
echo "✓ char_name.csv"

sed -i '1i\id,kind' comp_cast_type.csv
echo "✓ comp_cast_type.csv"

sed -i '1i\id,name,country_code,imdb_id,name_pcode_nf,name_pcode_sf,md5sum' company_name.csv
echo "✓ company_name.csv"

sed -i '1i\id,kind' company_type.csv
echo "✓ company_type.csv"

sed -i '1i\id,movie_id,subject_id,status_id' complete_cast.csv
echo "✓ complete_cast.csv"

sed -i '1i\id,info' info_type.csv
echo "✓ info_type.csv"

sed -i '1i\id,keyword,phonetic_code' keyword.csv
echo "✓ keyword.csv"

sed -i '1i\id,kind' kind_type.csv
echo "✓ kind_type.csv"

sed -i '1i\id,link' link_type.csv
echo "✓ link_type.csv"

sed -i '1i\id,movie_id,company_id,company_type_id,note' movie_companies.csv
echo "✓ movie_companies.csv"

sed -i '1i\id,movie_id,info_type_id,info,note' movie_info_idx.csv
echo "✓ movie_info_idx.csv"

sed -i '1i\id,movie_id,keyword_id' movie_keyword.csv
echo "✓ movie_keyword.csv"

sed -i '1i\id,movie_id,linked_movie_id,link_type_id' movie_link.csv
echo "✓ movie_link.csv"

sed -i '1i\id,name,imdb_index,imdb_id,gender,name_pcode_cf,name_pcode_nf,surname_pcode,md5sum' name.csv
echo "✓ name.csv"

sed -i '1i\id,role' role_type.csv
echo "✓ role_type.csv"

sed -i '1i\id,title,imdb_index,kind_id,production_year,imdb_id,phonetic_code,episode_of_id,season_nr,episode_nr,series_years,md5sum' title.csv
echo "✓ title.csv"

sed -i '1i\id,movie_id,info_type_id,info,note' movie_info.csv
echo "✓ movie_info.csv"

sed -i '1i\id,person_id,info_type_id,info,note' person_info.csv
echo "✓ person_info.csv"

echo ""
echo "All headers added successfully!"
echo "sed inserts the header at line 1 without rewriting the entire file."