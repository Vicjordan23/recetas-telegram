"""Correcciones a mano de generar.py, por slug de receta."""

# Ingredientes reescritos cuando el texto de la receta no se deja leer solo. Una lista vacía la deja sin tabla.
REESCRITAS = {
'flan-de-pistachos-en-freidora-de-aire':['80 g de azúcar','300 ml de leche entera','3 huevos','70 g de azúcar','50 g de pistachos'],
'rollitos-crujientes-de-tarta-de-queso-y-fresas-en-air-fryer':['225 g de queso crema','60 g de azúcar','200 g de fresas','11 obleas de rollito','Aceite de oliva en spray'],
'bombas-de-tarta-de-manzana-en-air-fryer':['2 manzanas','20 g de mantequilla','40 g de azúcar moreno','230 g de hojaldre','40 g de mantequilla','60 g de azúcar'],
'patatas-asadas-en-freidora-de-aire':['950 g de patatas','20 g de aceite','2 dientes de ajo'],
'granola-en-freidora-de-aire':['150 g de avena en copos','75 g de avellanas','30 g de semillas de chía','70 g de miel','30 ml de aceite'],
'magdalenas-sin-huevo-en-freidora-de-aire':['230 g de harina','200 ml de bebida de soja','120 g de azúcar','80 ml de aceite'],
'croquetas-de-espinacas-y-queso-en-freidora-de-aire':['250 g de espinacas','70 g de cebolla','50 g de mantequilla','70 g de harina','500 ml de leche','100 g de queso curado','2 huevos','150 g de pan rallado','5 g de aceite'],
'mazapan-casero-en-freidora-de-aire':['250 g de almendra molida','250 g de azúcar glas','1 clara de huevo','1 yema'],
'tronco-de-navidad-en-freidora-de-aire':['4 huevos','160 g de azúcar','100 g de harina','20 g de cacao','500 ml de nata','200 g de chocolate'],
'lombarda-de-navidad-en-freidora-de-aire':['1 kg de lombarda','2 manzanas','50 g de piñones','50 g de pasas','1 cebolla','2 dientes de ajo','1 cucharada de azúcar','Aceite'],
'queso-asado-canario-en-freidora-de-aire':['400 g de queso canario','30 ml de aceite'],
'roscon-de-reyes-en-freidora-de-aire':[],
'mejillones-tigre-en-freidora-de-aire':['500 g de mejillon cocido','150 g de gambas','70 g de cebolla','50 g de mantequilla','50 g de harina','500 ml de leche','1 huevo','60 g de pan rallado'],
'samosas-en-freidora-de-aire':['350 g de patatas','100 g de guisantes','80 g de cebolla','2 cucharadas de aceite','12 láminas de masa de samosa'],
'mac-and-cheese-bites-en-freidora-de-aire':[],
'bolitas-de-quark-en-freidora-de-aire':['250 g de quark','250 g de harina','80 g de azúcar','2 huevos','30 g de mantequilla'],
'rodajas-de-berenjena-rellenas-de-tomate-y-queso-crema-en-freidora-de-aire':['1 berenjena','2 cucharadas de aceite','150 g de queso crema','1 tomate','30 g de queso'],
'bagel-salmon-queso-crema-freidora-aire':['190 g de bagels ','120 g de queso crema','150 g de salmón ahumado'],
'san-jacobo-en-freidora-de-aire':['8 lonchas de jamón cocido','4 lonchas de queso','40 g de harina','1 huevo','80 g de pan rallado','5 g de aceite'],
'wrap-de-pollo-en-freidora-de-aire':['2 pechugas de pollo','2 tazas de cereales de maíz','2 huevos','4 tortillas de trigo','1 tomate','4 cucharadas de yogur','5 g de aceite'],
'quesadillas-de-pollo-en-freidora-de-aire':['4 tortillas de trigo','300 g de pollo cocido','200 g de queso','1 aguacate','1 tomate','5 g de aceite'],
'tempura-de-verduras-en-freidora-de-aire':['1 calabacín','1 berenjena','1 zanahoria','1 pimiento','160 g de harina','1 huevo','5 g de aceite'],
'croquetas-de-jamon-en-freidora-de-aire':['150 g de jamón serrano','50 g de mantequilla','60 g de harina','500 ml de leche','2 huevos','150 g de pan rallado','5 g de aceite'],
'entrecot-de-cerdo-en-freidora-de-aire':['450 g de entrecots de cerdo','10 g de aceite'],
'rabo-de-toro-en-freidora-de-aire':[],
'empanadillas-de-manzana-estilo-americano-en-freidora-de-aire':['2 láminas de hojaldre','3 manzanas','60 g de azúcar','20 g de mantequilla','1 huevo','80 g de azúcar glas'],
'pretzels-caseros-en-freidora-de-aire-crujientes-y-con-sal-gorda':['500 g de harina','30 g de mantequilla','1 cucharada de azúcar','1 huevo'],
'pisto-en-freidora-de-aire':['1 calabacín','270 g de berenjena','2 pimientos','1 cebolla','250 g de tomate triturado','3 cucharadas de aceite'],
'arroz-con-leche-cremoso-en-freidora-de-aire':['100 g de arroz','750 ml de leche','70 g de azúcar'],
}
# Versiones, cantidades sin cerrar o platos en los que buena parte no se come: sin tabla
EXCLUIDAS = {'careta-de-cerdo-en-freidora-de-aire','pato-a-la-naranja-en-freidora-de-aire','torreznos-crujientes-en-freidora-de-aire','bacon-crujiente-freidora-de-aire','ajos-asados-en-freidora-de-aire','pan-sin-gluten-en-freidora-de-aire','costilla-de-ternera-en-freidora-de-aire','redondo-de-ternera-en-freidora-de-aire','muslitos-de-mar-en-freidora-de-aire','salsa-de-tomates-asados-en-freidora-de-aire','perritos-calientes-en-freidora-de-aire','sandwich-cubano-en-freidora-de-aire','codillo-de-cerdo-en-freidora-de-aire','pulpo-en-freidora-de-aire'}
# Raciones cuando la ficha de la receta no las da claras
RACIONES = {'dorada-en-freidora-de-aire':'2','filetes-rusos-en-freidora-de-aire':'4','brochetas-de-carne-en-freidora-de-aire':'4','presa-iberica-en-freidora-de-aire':'4','secreto-de-cerdo-en-freidora-de-aire':'4'}
