import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image as RLImage,
    KeepTogether
)
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.enums import (
    TA_RIGHT,
    TA_CENTER,
    TA_LEFT
)

def formato_moneda(valor: float, moneda: str = "COP") -> str:
    if moneda == "USD":
        return f"US$ {valor:,.2f}"
    return f"$ {valor:,.0f}".replace(",", ".")

def generar_documento_pdf(
    datos_oferta: dict,
    productos: list,
    ruta_pdf: str
):
    doc = SimpleDocTemplate(
        ruta_pdf,
        pagesize=letter,
        leftMargin=24,
        rightMargin=24,
        topMargin=24,
        bottomMargin=24
    )

    moneda = datos_oferta.get("moneda", "COP")
    estilos = getSampleStyleSheet()
    
    style_oferta = ParagraphStyle(
        'Oferta',
        fontName='Helvetica-Bold',
        fontSize=12,
        textColor=colors.HexColor('#003366'),
        alignment=TA_RIGHT
    )
    style_fecha_r = ParagraphStyle(
        'FechaR',
        fontName='Helvetica',
        fontSize=9.5,
        alignment=TA_RIGHT
    )
    style_cliente = ParagraphStyle(
        'Cliente',
        fontName='Helvetica',
        fontSize=9,
        leading=13
    )
    style_saludo = ParagraphStyle(
        'Saludo',
        fontName='Helvetica',
        fontSize=8.5,
        leading=12
    )
    style_th = ParagraphStyle(
        'TH',
        fontName='Helvetica-Bold',
        fontSize=8,
        textColor=colors.white,
        alignment=TA_CENTER
    )
    style_td = ParagraphStyle(
        'TD',
        fontName='Helvetica',
        fontSize=7.5,
        leading=10,
        alignment=TA_LEFT
    )
    style_td_c = ParagraphStyle(
        'TDC',
        fontName='Helvetica',
        fontSize=7.5,
        leading=10,
        alignment=TA_CENTER
    )
    style_td_bold = ParagraphStyle(
        'TDBold',
        fontName='Helvetica-Bold',
        fontSize=8,
        alignment=TA_CENTER
    )
    style_clausula_t = ParagraphStyle(
        'CT',
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor('#003366')
    )
    style_clausula_p = ParagraphStyle(
        'CP',
        fontName='Helvetica',
        fontSize=8,
        leading=11
    )
    style_firma = ParagraphStyle(
        'Firma',
        fontName='Helvetica',
        fontSize=8.5,
        leading=12
    )

    story = []

    # 1. ENCABEZADO CON LOGO
    num_of = datos_oferta.get(
        'numero_oferta',
        'BMZL201449'
    )
    fec = datos_oferta.get(
        "ciudad_fecha",
        "Manizales"
    )

    if os.path.exists("logo.png"):
        img_logo = RLImage(
            "logo.png",
            width=95,
            height=60
        )
    else:
        img_logo = Paragraph(
            "<b>G. BARCO S.A.</b>",
            style_clausula_t
        )

    bloque_derecho = [
        Paragraph(
            f"Oferta: {num_of}",
            style_oferta
        ),
        Spacer(1, 4),
        Paragraph(
            fec,
            style_fecha_r
        )
    ]

    header_table = Table(
        [[img_logo, bloque_derecho]],
        colWidths=[280, 284]
    )
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (0, 0), 'LEFT'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 22))

    # 2. CLIENTE
    cli = datos_oferta.get('cliente', '').upper()
    nit = datos_oferta.get('nit', '')
    con = datos_oferta.get('contacto', '')
    ciu = datos_oferta.get('ciudad_cliente', 'Pereira')
    
    texto_cliente = f"""
    <b>SEÑORES:</b><br/>
    <b>{cli}</b><br/>
    Nit: {nit}<br/>
    {con}<br/>
    {ciu}
    """
    story.append(Paragraph(texto_cliente, style_cliente))
    story.append(Spacer(1, 18))

    saludo_txt = (
        "Estimado Cliente,<br/>"
        "Atendiendo a su amable solicitud, en <b>G. BARCO S.A.</b> "
        "nos complace presentar a su consideración nuestra propuesta "
        "comercial para la adquisición de los siguientes equipos:"
    )
    story.append(Paragraph(saludo_txt, style_saludo))
    story.append(Spacer(1, 12))

    # 3. TABLA PRODUCTOS
    story.append(Paragraph(
        "<b>Descripción de los productos:</b>",
        style_clausula_t
    ))
    story.append(Spacer(1, 6))

    encabezados = [
        Paragraph("Imagen", style_th),
        Paragraph("Ítem", style_th),
        Paragraph("Referencia", style_th),
        Paragraph("Descripción", style_th),
        Paragraph("Cant.", style_th),
        Paragraph(f"P. Unit ({moneda})", style_th),
        Paragraph("IVA 19%", style_th),
        Paragraph("Subtotal", style_th),
        Paragraph("Garantía", style_th),
        Paragraph("Visitas", style_th)
    ]
    
    data_tabla = [encabezados]
    subtotal_gral = 0.0
    iva_gral = 0.0

    for idx, prod in enumerate(productos, start=1):
        cant = prod.get("cantidad", 1)
        p_u = prod.get("precio_unitario", 0.0)
        sub = cant * p_u
        iva = sub * 0.19
        subtotal_gral += sub
        iva_gral += iva

        img_celda = Paragraph("[Sin foto]", style_td_c)
        img_p = prod.get("imagen_path")
        if img_p and os.path.exists(img_p):
            try:
                img_celda = RLImage(
                    img_p,
                    width=48,
                    height=44
                )
            except Exception:
                pass

        gar_prod = str(prod.get("garantia", "12 meses"))
        vis_prod = str(prod.get("visitas", "2/año"))

        fila = [
            img_celda,
            Paragraph(str(idx), style_td_c),
            Paragraph(str(prod.get("referencia", "")), style_td_c),
            Paragraph(str(prod.get("descripcion", "")), style_td),
            Paragraph(str(cant), style_td_c),
            Paragraph(formato_moneda(p_u, moneda), style_td_c),
            Paragraph(formato_moneda(iva, moneda), style_td_c),
            Paragraph(formato_moneda(sub, moneda), style_td_c),
            Paragraph(gar_prod, style_td_c),
            Paragraph(vis_prod, style_td_c)
        ]
        data_tabla.append(fila)

    col_widths = [54, 24, 70, 142, 28, 64, 58, 66, 48, 40]
    tabla_pdf = Table(data_tabla, colWidths=col_widths, repeatRows=1)
    tabla_pdf.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#B0C4DE')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(tabla_pdf)
    story.append(Spacer(1, 14))

    # 4. RESUMEN
    tot_gral = subtotal_gral + iva_gral
    data_resumen = [
        [
            Paragraph("<b>SUBTOTAL:</b>", style_td),
            Paragraph(formato_moneda(subtotal_gral, moneda), style_td_c)
        ],
        [
            Paragraph("<b>IVA (19%):</b>", style_td),
            Paragraph(formato_moneda(iva_gral, moneda), style_td_c)
        ],
        [
            Paragraph("<b>TOTAL OFERTA:</b>", style_td),
            Paragraph(f"<b>{formato_moneda(tot_gral, moneda)}</b>", style_td_bold)
        ]
    ]
    t_resumen = Table(data_resumen, colWidths=[100, 95], hAlign='RIGHT')
    t_resumen.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CCCCCC')),
        ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#EBF3FB')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(t_resumen)
    story.append(Spacer(1, 16))

    # 5. CONDICIONES COMERCIALES DINÁMICAS
    val_txt = datos_oferta.get(
        "validez",
        "Pesos colombianos / Hasta 30 días."
    )
    ent_txt = datos_oferta.get(
        "entrega",
        "Cinco (5) días salvo previa venta."
    )
    pag_txt = datos_oferta.get(
        "forma_pago",
        "90 días."
    )
    ins_txt = datos_oferta.get(
        "instalacion",
        "Los equipos se entregarán instalados y funcionando a entera satisfacción en la ciudad de compra."
    )
    gar_txt = datos_oferta.get(
        "garantia_texto",
        "Doce (12) meses contra defectos de fabricación exclusivamente."
    )
    mant_prev = datos_oferta.get(
        "mantenimiento_preventivo",
        "Dos (2) visitas anuales durante la vigencia de la garantía."
    )

    condiciones = [
        ("MONEDA / VALIDEZ", val_txt),
        ("PLAZO DE ENTREGA", ent_txt),
        ("FORMA DE PAGO", pag_txt),
        ("GARANTÍA", gar_txt),
        ("INSTALACIÓN", ins_txt),
        ("MANTENIMIENTO PREVENTIVO", mant_prev),
        ("MANTENIMIENTO CORRECTIVO", "Ilimitado durante la vigencia de la garantía."),
        ("ENTRENAMIENTO Y CAPACITACIÓN", "Ilimitada durante la vida útil del equipo.")
    ]

    for tit, cont in condiciones:
        story.append(Paragraph(f"<b>{tit}:</b> {cont}", style_clausula_p))
        story.append(Spacer(1, 4))

    # 6. FIRMA
    story.append(Spacer(1, 26))
    
    bloque_firma = []
    bloque_firma.append(Paragraph("Cordialmente,", style_firma))
    bloque_firma.append(Spacer(1, 35))
    bloque_firma.append(Paragraph("________________________________________________", style_firma))
    bloque_firma.append(Paragraph("<b>ALEJANDRO VALENCIA VARGAS</b>", style_firma))
    bloque_firma.append(Paragraph("Representante de Ventas 360", style_firma))
    bloque_firma.append(Paragraph("<b>G. BARCO S.A.</b> | Cel: 3117662264", style_firma))
    
    story.append(KeepTogether(bloque_firma))

    doc.build(story)
