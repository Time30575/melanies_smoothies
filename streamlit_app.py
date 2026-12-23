# Import python packages
import streamlit as st
import requests
import pandas as pd
from snowflake.snowpark.functions import col


# Write directly to the app
st.title(f"Customized your smoothies :cup_with_straw: {st.__version__}")
st.write(
  """Choose the fruits you want in your custom Smoothie!
  """
)

name_on_order = st.text_input("Name of Smoothies:")
st.write("The name on your Smoothies will be: ", name_on_order)

cnx = st.connection("snowflake")
session = cnx.session()

# Use .sql() and convert to a plain list to bypass the Snowpark analyzer bug
#my_dataframe = session.sql("SELECT FRUIT_NAME,SEARCH_ON FROM smoothies.public.fruit_options")
my_dataframe = session.table("smoothies.public.fruit_options").select(col('FRUIT_NAME'),col('SEARCH_ON'))
#st.dataframe(data=my_dataframe, use_container_width=True)
#st.stop()


pd_df = my_dataframe.to_pandas()
st.dataframe(pd_df)
st.stop()


ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    fruit_options,
    max_selections=5
)

if ingredients_list:
    ingredients_string = ''

    for fruit_chosen in ingredients_list:
            ingredients_string = ingredients_string + fruit_chosen + ' '

            search_on=pd_df.loc[pd_df['FRUIT_NAME'] == fruit_chosen, 'SEARCH_ON'].iloc[0]
            st.write('The search value for ', fruit_chosen,' is ', search_on, '.')

            st.subheader(fruit_chosen + ' Nutrition Information')
            smoothiefroot_response = requests.get("https://my.smoothiefroot.com/api/fruit/{search_on}")
            sf_df = st.dataframe(data=smoothiefroot_response.json(),use_container_width=True)
    
    if st.button("Submit Order", type="primary"):
        

        # Escape single quotes in name_on_order just in case
        safe_name = name_on_order.replace("'", "''")

        my_insert_stmt = f"""
            INSERT INTO smoothies.public.orders(ingredients, name_on_order)
            VALUES ('{ingredients_string}', '{safe_name}')
        """

        if ingredients_string:
            session.sql(my_insert_stmt).collect()
            st.success(f'Your Smoothie is ordered, {name_on_order}!', icon="✅")


# New section to display smoothiefroot nutrition information

