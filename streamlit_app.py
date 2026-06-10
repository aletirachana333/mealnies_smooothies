import streamlit as st
# from snowflake.snowpark.context import get_active_session
from snowflake.snowpark.functions import col, when_matched

# Page title
st.title("🥤 Pending Smoothie Orders 🥤")
st.write("Orders that need to be filled.")

session = get_active_session()

# Get only unfilled orders
my_dataframe = (
    session.table("smoothies.public.orders")
    .filter(col("ORDER_FILLED") == False)
)

# If pending orders exist
if my_dataframe.count() > 0:

    editable_df = st.data_editor(my_dataframe)

    submitted = st.button("Submit")

    if submitted:

        og_dataset = session.table("smoothies.public.orders")
        edited_dataset = session.create_dataframe(editable_df)

        try:
            og_dataset.merge(
                edited_dataset,
                (og_dataset["ORDER_UID"] == edited_dataset["ORDER_UID"]),
                [
                    when_matched().update(
                        {"ORDER_FILLED": edited_dataset["ORDER_FILLED"]}
                    )
                ]
            )

            st.success("Order(s) Updated!", icon="👍")

        except Exception as e:
            st.error(f"Something went wrong: {e}")

else:
    st.success("There are no pending orders right now.", icon="👍")
    cnx=st.connection("snowflake")
    session=cnx.session()
