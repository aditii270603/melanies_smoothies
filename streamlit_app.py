# Import python packages
import streamlit as st
import os
from snowflake.snowpark.functions import col

# Write directly to the app
st.title(f"Customize your smoothie :cup_with_straw:")
st.write(
  """Choose the fruits you want in your custom smoothie
  """
)

name_on_order = st.text_input('Name on Smoothie:')
st.write('The name on your Smoothie will be:', name_on_order)

from cryptography.hazmat.primitives import serialization
import snowflake.connector

private_key = st.secrets["connections"]["snowflake"]["private_key"]

private_key_obj = serialization.load_pem_private_key(
    private_key.encode("utf-8"),
    password=None
)

private_key_der = private_key_obj.private_bytes(
    encoding=serialization.Encoding.DER,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption()
)

conn = snowflake.connector.connect(
    account=st.secrets["connections"]["snowflake"]["account"],
    user=st.secrets["connections"]["snowflake"]["user"],
    private_key=private_key_der,
    role=st.secrets["connections"]["snowflake"]["role"],
    warehouse=st.secrets["connections"]["snowflake"]["warehouse"],
    database=st.secrets["connections"]["snowflake"]["database"],
    schema=st.secrets["connections"]["snowflake"]["schema"]
)

from snowflake.snowpark import Session

session = Session.builder.configs({"connection": conn}).create()

my_dataframe = session.table("smoothies.public.fruit_options").select(col('FRUIT_NAME'))
# st.dataframe(data=my_dataframe, use_container_width=True)

ingredients_list = st.multiselect('Choose upto 5 ingredients:', my_dataframe, max_selections=5)

if ingredients_list:
    ingredients_string = ''

    for  fruit_chosen in ingredients_list:
         ingredients_string += fruit_chosen + ' '

    # st.write(ingredients_list)

    my_insert_stmt = """ insert into smoothies.public.orders(ingredients, name_on_order)
                values ('""" + ingredients_string + """', '""" + name_on_order + """')"""
                
    st.write(my_insert_stmt)
    # st.stop()
    time_to_insert = st.button('Submit Order')
    if time_to_insert:
        session.sql(my_insert_stmt).collect()
        st.success('Your Smoothie is ordered!', icon="✅")


