import pandas as pd
import matplotlib.pyplot as plt
import os
import db

def generate_stats_plot(user_id):
    conn = db.get_connection()
    query = f"SELECT date, mood, productivity FROM records WHERE user_id = {user_id}"
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    if df.empty:
        return None
        
    df = df.sort_values(by="date")
    
    plt.figure(figsize=(8, 4))
    
    plt.plot(df['date'], df['mood'], marker='o', linestyle='-', label='Настроение', color='blue')
    plt.plot(df['date'], df['productivity'], marker='s', linestyle='--', label='Продуктивность', color='green')
    
    plt.title('Мой дневник продуктивности')
    plt.xlabel('Дата')
    plt.ylabel('Оценка (1-5)')
    plt.ylim(0.5, 5.5)  
    plt.grid(True, linestyle=':')
    plt.legend()
    
    photo_path = f"DbFiles/stats_{user_id}.png"
    plt.savefig(photo_path, bbox_inches='tight')
    plt.close()
    
    return photo_path