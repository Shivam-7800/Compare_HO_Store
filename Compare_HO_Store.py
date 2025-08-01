

import pyodbc
import json
import pandas as pd

def read_config(path):
    with open(path, 'r') as file:
        return json.load(file)

def connect(cfg):
    return pyodbc.connect(
        f"DRIVER={{SQL Server}};"
        f"SERVER={cfg['SERVER']};"

        f"DATABASE={cfg['DataBase']};"
        f"UID={cfg['USER ID ']};"
        f"PWD={cfg['PWD']}"
    )

def main():
    config = read_config(r"D:\download\python Query\New folder\parsed_outlet_config.json")

    # Connect to HO server once
    ho_conn = connect(config['HO_SERVER'])
    ho_query = "SELECT No_, Merchant_Id, IMEI, SecurityToken, MerchantStorePosCode FROM [Barbeque Nation Hospitality L$Store]"
    ho_df = pd.read_sql(ho_query, ho_conn).set_index('No_')

    comparison_results = []

    # Loop through each store server
    for store_cfg in config['servers']:
        try:
            store_conn = connect(store_cfg)
            store_query = "SELECT No_, Merchant_Id, IMEI, SecurityToken, MerchantStorePosCode FROM [Barbeque Nation Hospitality L$Store]"
            store_df = pd.read_sql(store_query, store_conn).set_index('No_')

            # Find common No_
            common_keys = ho_df.index.intersection(store_df.index)

            for no_ in common_keys:
                ho_row = ho_df.loc[no_]
                store_row = store_df.loc[no_]

                # Compare row by row
                if not ho_row.equals(store_row):
                    diff = {'No_': no_, 'StoreDB': store_cfg['DataBase']}
                    for col in ho_df.columns:
                        diff[f'Store_{col}'] = store_row[col]
                        diff[f'HO_{col}'] = ho_row[col]
                    comparison_results.append(diff)

        except Exception as e:
            print(f"❌ Error connecting or querying {store_cfg['DataBase']}: {e}")

    # Export comparison
    if comparison_results:
        final_df = pd.DataFrame(comparison_results)
        final_df.to_excel(r"D:\download\python Query\New folder\HO_vs_Stores_Differences.xlsx", index=False)
        print("✅ Differences exported to Excel.")
    else:
        print("✅ No differences found. All values match.")

if __name__ == "__main__":
    main()
