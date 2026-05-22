import streamlit as st
import pandas as pd
import json
import os
from dotenv import load_dotenv
from google import genai
from PIL import Image

# Cargar variables de entorno
load_dotenv()

# Configuración de página
st.set_page_config(
    page_title="Auditor Agéntico de Facturación",
    page_icon="🕵️",
    layout="wide"
)

st.title("🕵️ Auditor Agéntico de Facturación de Siniestros")
st.markdown("""
Esta aplicación utiliza Inteligencia Artificial para auditar facturas enviadas por talleres mecánicos. 
Compara los items cobrados contra el tarifario acordado y la siniestralidad reportada.
""")

# Intentar cargar API Key
api_key = os.environ.get("GEMINI_API_KEY")

with st.sidebar:
    st.header("⚙️ Configuración")
    if not api_key:
        api_key_input = st.text_input("Ingresa tu Gemini API Key:", type="password")
        if api_key_input:
            api_key = api_key_input
    else:
        st.success("API Key cargada desde entorno.")
    
    st.markdown("---")
    st.markdown("**Bases del Reto 2:**")
    st.markdown("- Verificar precios vs Tarifario.")
    st.markdown("- Verificar correspondencia vs Siniestro.")
    st.markdown("- Detectar duplicados.")

# Cargar mock data
@st.cache_data
def cargar_datos():
    try:
        tarifario = pd.read_csv("data/tarifario.csv")
        with open("data/siniestro.json", "r", encoding="utf-8") as f:
            siniestro = json.load(f)
        return tarifario, siniestro
    except Exception as e:
        return None, None

tarifario_df, siniestro_data = cargar_datos()

if tarifario_df is not None and siniestro_data is not None:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Tarifario Acordado")
        st.dataframe(tarifario_df, use_container_width=True)
        
    with col2:
        st.subheader("🚗 Reporte de Siniestralidad")
        st.json(siniestro_data)
else:
    st.error("No se encontraron los datos de prueba (tarifario.csv o siniestro.json).")

st.markdown("---")
st.subheader("🧾 Subir Factura para Auditoría")
archivo_factura = st.file_uploader("Sube la factura del taller (Imagen o PDF)", type=["png", "jpg", "jpeg", "pdf"])

if archivo_factura is not None:
    # Mostrar la factura
    st.image(archivo_factura, caption="Factura Original", use_container_width=True)
    
    if st.button("🚀 Iniciar Auditoría", type="primary"):
        if not api_key:
            st.error("Por favor, configura tu API Key de Gemini en el panel lateral.")
        else:
            with st.spinner("Analizando factura con Gemini..."):
                try:
                    # Inicializar cliente Gemini
                    client = genai.Client(api_key=api_key)
                    
                    # Cargar imagen para enviar a Gemini
                    img_factura = Image.open(archivo_factura)
                    
                    prompt = f"""
                    Eres un Auditor de Aseguradora experto. Tu tarea es analizar la factura adjunta (emitida por un taller mecánico) 
                    y compararla contra el Tarifario Acordado y el Reporte de Siniestro para detectar anomalías.

                    Tarifario Acordado (Precios Máximos):
                    {tarifario_df.to_csv(index=False)}

                    Reporte de Siniestro:
                    {json.dumps(siniestro_data, indent=2, ensure_ascii=False)}

                    Debes detectar:
                    1. Sobreprecios (si cobran más de lo acordado en el tarifario).
                    2. Partes/Insumos que NO corresponden a la zona de impacto del accidente.
                    3. Cobros duplicados.

                    Responde en formato JSON válido (sin marcas markdown de código) con la siguiente estructura exacta:
                    {{
                        "factura_analizada": "Número o referencia de la factura",
                        "hallazgos": [
                            {{
                                "item": "Descripción del repuesto o mano de obra",
                                "tipo_anomalia": "Sobreprecio | No Corresponde al Siniestro | Duplicado | Aprobado",
                                "descripcion": "Explicación breve del hallazgo."
                            }}
                        ],
                        "total_facturado": 0.0,
                        "total_aprobado_sugerido": 0.0,
                        "conclusion": "Breve resumen de la auditoría."
                    }}
                    """
                    
                    response = client.models.generate_content(
                        model='gemini-1.5-flash',
                        contents=[img_factura, prompt]
                    )
                    
                    # Limpiar texto por si devuelve marcas de markdown (```json ... ```)
                    res_text = response.text.replace("```json", "").replace("```", "").strip()
                    
                    try:
                        resultado_json = json.loads(res_text)
                        
                        st.subheader("✅ Resultado de la Auditoría")
                        st.success(resultado_json.get("conclusion", "Auditoría completada."))
                        
                        hallazgos = resultado_json.get("hallazgos", [])
                        if hallazgos:
                            st.write("### Detalle de Hallazgos")
                            for h in hallazgos:
                                tipo = h.get('tipo_anomalia', '')
                                icon = "✅" if tipo == "Aprobado" else "⚠️"
                                color = "normal" if tipo == "Aprobado" else "red"
                                st.markdown(f"- {icon} **{h.get('item')}** ({tipo}): {h.get('descripcion')}")
                                
                        col_tot1, col_tot2 = st.columns(2)
                        col_tot1.metric("Total Facturado", f"${resultado_json.get('total_facturado', 0)}")
                        col_tot2.metric("Total Aprobado Sugerido", f"${resultado_json.get('total_aprobado_sugerido', 0)}")
                        
                    except json.JSONDecodeError:
                        st.error("Error al decodificar la respuesta JSON. Respuesta original:")
                        st.text(res_text)
                        
                except Exception as e:
                    st.error(f"Error durante el análisis: {str(e)}")
