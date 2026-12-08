# -*- coding: utf-8 -*-

import json

def jsonEntrada ():
	data = {}

	data['valdiv'] ={
		"nota" : u"Principales mapas que se utilizan para la validación geográfica por división política",
		"nomColumns" : u"Clave del mapa;Nombre del mapa;Fuente",
		"casoval": ["Caso 1","Caso 2","Caso 3","Caso 4"],
		"tipos": [
			# México
			{ 
				"nombre" : u"México",
				"tipoVal" : ["terrestre" , "marino" , "islas"],
				"msjTerrestre":u"Seleccione un mapa de la lista\n para la validación a país, estado y municipio",
				"terrestre" : [
					#muni_2024gw
					{ 
						"cveMapa" : u"muni_2024gw",
						"nomMapa" : u"División municipal de México 2024",    
						"anio" : u"2024",  
						"fuente" : u"INEGI",
						"abrev": "MX", 
						"cita" : u"INEGI, 2024. División política municipal, 1:250000. 2024, escala: 1:250000. Instituto Nacional de Estadística y Geografía. México.",
						"selec" : False,
						"cbox" : False,
						"reciente": True,
					},
					#muni_2022gw
					{ 
						"cveMapa" : u"muni_2022gw",
						"nomMapa" : u"División municipal de México 2022",    
						"anio" : u"2022",  
						"fuente" : u"INEGI",
						"abrev": "MX", 
						"cita" : u"INEGI, 2022. División política municipal, 1:250000. 2022, escala: 1:250000. Instituto Nacional de Estadística y Geografía. México.",
						"selec" : False,
						"cbox" : False,
						"reciente": True,
					},
					#muni_2020gw
					{ 
						"cveMapa" : u"muni_2020gw",
						"nomMapa" : u"División municipal de México 2020",    
						"anio" : u"2020",  
						"fuente" : u"INEGI",
						"abrev": "MX", 
						"cita" : u"INEGI. 2021.División política municipal, 1:250000. 2020, escala 1:2500000. Instituto Nacional de Estadística y Geografía. México.",
						"selec" : False,
						"cbox" : False,
						"reciente": True,
					},
					#muni_2018gw
					{ 
						"cveMapa" : u"muni_2018gw",
						"nomMapa" : u"División municipal de México 2018",    
						"anio" : u"2018",  
						"fuente" : u"INEGI",
						"abrev": "MX",  
						"cita" : u"INEGI. 2018. División política municipal, escala 1:250000. 2018. Instituto Nacional de Estadística Geografía e Informática. México.",
						"selec" : False,
						"cbox" : False,
						"reciente": False,
					},
					#muni_2016gw
					{ 
						"cveMapa" : u"muni_2016gw",
						"nomMapa" : u"División municipal de México 2016",    
						"anio" : u"2016",  
						"fuente" : u"INEGI",  
						"abrev": "MX",
						"cita" : u"INEGI. 2016. División política municipal, escala 1:250000. 2016. Instituto Nacional de Estadística Geografía e Informática. México.",
						"selec" : False,		
						"cbox" : False,
						"reciente": False,
					},
					#muni_2015gw
					{ 
						"cveMapa" : u"muni_2015gw", 
						"nomMapa" : u"División municipal de México 2015",  
						"anio" : u"2015",  
						"fuente" : u"INEGI",  
						"abrev": "MX",   
						"cita" : u"INEGI. 2015. División política municipal, escala 1:250000. 2015. Instituto Nacional de Estadística Geografía e Informática. México.", 
						"selec" : False,	
						"cbox" : False,	
						"reciente": False,
					},
					#muni_2010gw
					{ 
						"cveMapa" : u"muni_2010gw",
						"nomMapa" : u"División municipal de México 2010",   
						"anio" : u"2010",  
						"fuente" : u"INEGI",
						"abrev": "MX",     
						"cita" : u"INEGI. 2010. División política municipal, escala 1:250000. 2010. Instituto Nacional de Estadística Geografía e Informática. México.",
						"selec" : False,	
						"cbox" : False,	
						"reciente": False,
					},
					#muni_2005gw
					{ 
						"cveMapa" : u"muni_2005gw",
						"nomMapa" : u"División municipal de México 2005",   
						"anio" : u"2005",  
						"fuente" : u"INEGI", 
						"abrev": "MX",   
						"cita" : u"INEGI. 2005. División política municipal, escala 1:250000. 2005. Instituto Nacional de Estadística Geografía e Informática. México.",
						"selec" : False,	
						"cbox" : False,	
						"reciente": False,
					},
					#muni_2000gw
					{ 
						"cveMapa" : u"muni_2000gw",  
						"nomMapa" : u"División municipal de México 2000", 
						"anio" : u"2000",  
						"fuente" : u"INEGI", 
						"abrev": "MX",   
						"cita" : u"INEGI. 2000. División política municipal, escala 1:250000. 2000. Instituto Nacional de Estadística Geografía e Informática. México.",
						"selec" : False,	
						"cbox" : False,	
						"reciente": False,
					},
					#muni_1995gw
					{ 
						"cveMapa" : u"muni_1995gw",
						"nomMapa" : u"División municipal de México 1995",   
						"anio" : u"1995",  
						"fuente" : u"INEGI",  
						"abrev": "MX",    
						"cita" : u"CONABIO. 2000. División política municipal, escala 1:250000. 1995. Comisión Nacional para el Conocimiento y Uso de la Biodiversidad, Instituto de Geografía, Universidad Nacional Autónoma de México. México",
						"selec" : False,	
						"cbox" : False,	
						"reciente": False,
					},
					#muni_1995ig
					{ 
						"cveMapa" : u"muni_1995ig",  
						"nomMapa" : u"División municipal de México 1995", 
						"anio" : u"1995",  
						"fuente" : u"Instituto de Geografía",  
						"abrev": "MX",   
						"cita" : u"INEGI. 1995. División política municipal, escala 1:250000. 1995. Instituto Nacional de Estadística Geografía e Informática. México.",
						"selec" : False,
						"cbox" : False,	
						"reciente": False,	
					},
					#muni_1990gw
					{ 
						"cveMapa" : u"muni_1990gw", 
						"nomMapa" : u"División municipal de México 1990",  
						"anio" : u"1990",  
						"fuente" : u"INEGI",    
						"abrev": "MX",  
						"cita" : u"INEGI. 1990. División política municipal, escala 1:250000. 1990. Instituto Nacional de Estadística Geografía e Informática. México.",
						"selec" : False,
						"cbox" : False,
						"reciente": False,
					},
				],
				"marino" : [
					{ 
						"cveMapa" : u"zeegw2024",
						"nomMapa" : u"Zona Económica Exclusiva (ZEE)",    
						"anio" : u"2024",  
						"fuente" : u"INEGI",
						"abrev": "MX", 
						"cita" :  u"CONABIO. 2011. Zona Económica Exclusiva de México. Modificado de INEGI Lugo-Hupb J., et al. (1990).",
						"selec" : False,	
						"cbox" : False,	
					},
				],
			},
			#SNIB  sin Fronteras
			{ 
				"nombre" : u"SNIB",  
				"tipoVal" : ["terrestre" , "marino" ],
				"selecVal" : [False , False ],
                "valMarino" : "aplica" , 
                "msjTerrestre":u"Seleccione los mapas 'snibGadmSf' , 'snib_zmt'\npara la validación de 'SNIB SIN FRONTERAS'",
				"terrestre" : [
					{ 
						"cveMapa" : u"sfyca",
						"nomMapa" : u"Mapa de validación SNIB SF y CA",    
						"anio" : u"2020",#u"2018",  
						"fuente" : u"CONABIO",
						"abrev": "WSNIB",  
						"cita" : u"CCONABIO. 2020. Limites administrativos Centroamérica. edición: 1.",
						"selec" : True,
						"cbox" : False,
					},
				],
				"marino" : [
					{ 
						"cveMapa" : u"vzeesf1gw_3",#u"snib_zmt",
						"nomMapa" : u"Zona Económica Exclusiva (ZEE) SNIB SF y CA",
						"anio" : u"2019",#u"2018",  
						"fuente" : u"CONABIO",
						"abrev": "WSNIB",  
						"cita" : u"CONABIO, 2019. Mapa de validación en la Zona económica exclusiva para los sitios marinos de Estados Unidos de América, Centroamérica, Caribe y Colombia. edición: 1. México.",
						"selec" : True,
						"cbox" : False,
					},
				],	
			},
			#Otros Paises
			{ 
				"nombre" : u"Paises",  
				"tipoVal" : ["terrestre"],
				"selecVal" : [False ],
				"valMarino" : "no aplica" , 
				"msjTerrestre":u"Seleccione el mapa 'paises'",
				"terrestre" : [
					{ 
						"cveMapa" : u"gadm36_1_EdoMun", 
						"nomMapa" : u"Mapa de división política ESRI 2012", 
						"anio" : u"2012",  
						"fuente" : u"ESRI",  
						"abrev": "W",  
						"cita" : False,
						"selec" : False,
						"cbox" : False,
					},
				],
				"marino" : [
					{ 
						"cveMapa" : u"zee_mundial", 
						"nomMapa" : u"Mapa de división política ESRI 2012", 
						"anio" : u"2012",  
						"fuente" : u"ESRI",  
						"abrev": "W",  
						"cita" : False,
						"selec" : False,
						"cbox" : False,
					},
				]
			},
		]
	},

	data['sql'] ={
		"deleteTable" : "DELETE FROM '{#param}' ",
		"dropTable" : "DROP TABLE IF EXISTS  \"{#param}\" ",
		"deleteGeom" : "DELETE FROM 'geometry_columns' WHERE f_table_name = '{#param}' ",
		"deleteDupli" : "DELETE FROM '{#param}' WHERE rowid NOT IN ( SELECT MIN(rowid) FROM '{#param}' GROUP BY idval)",
		"createTable" : "CREATE TABLE '{#param}'  (id integer , idval TEXT(255) ,  nompais TEXT(255) ,  cvepais TEXT(20) ,  nomedo TEXT(255) ,  cveedo TEXT(20),  nommun TEXT(255) ,  cvemun TEXT(20),  nomloc TEXT(255) , latitud TEXT(255) , longitud TEXT(255), caso TEXT(255) )",
		"createTableAs" : "CREATE TABLE '{#param}' AS SELECT * FROM 'validacionpem'",
		"selectRecover" : "SELECT RecoverGeometryColumn ( '{#param}' ,'geom', 4326 ,'MULTIPOINT' , 2)",
		"insertaTabla" : "INSERT INTO '{#param}'  (id , idval  ,  nompais ,  cvepais , nomedo  ,  cveedo , nommun  ,  cvemun , nomloc  , latitud  , longitud , caso) VALUES ",
		"insertIntoGeomData" : "INSERT INTO '{#param}'  (PKUID , geom , idval  ,  nompais ,  cvepais , nomedo  ,  cveedo , nommun  , cvemun ,  nomloc  , latitud  , longitud, caso ) ",
		"insertIntoGeom" : "INSERT INTO '{#param}'  (PKUID , geom , idval  ,  nompais ,  nomedo  ,  nommun  ,  nomloc  , latitud  , longitud , valorpais, valoredo, valormun , cvepais , cveedo, cvemun, anio)  ",
		"selectAllTable" : "SELECT PKUID , geom ,  idval , nompais ,  nomedo  ,  nommun  ,  nomloc , latitud  , longitud , valorpais, valoredo, valormun , cvepais , cveedo , cvemun, anio FROM '{#param}' WHERE caso = '{#caso}' ",
		"selectCountTable" : "SELECT COUNT (*) FROM '{#param}' ",
		"selectTable" : "SELECT PKUID , geom , idval , nompais ,  nomedo  ,  nommun  ,  nomloc , latitud  , longitud , valorpais, valoredo, valormun , cvepais, cveedo, cvemun, anio FROM '{#param}'",
		"selectJoin": "SELECT A.PKUID , A.geom, A.idval, A.cvepais , A.nompais, A.cveedo ,A.nomedo, A.cvemun, A.nommun, A.nomloc, A.latitud, A.longitud , B.cvepaismap, B.nompaismap,  B.cveedomap , B.nomedomap, B.cvemunmap, B.nommunmap , B.distpais, B.distedo, B.distmuni, B.valpaismap, B.valedomap  ,  B.valmunmap  , B.pval, A.caso , A.valorpais, A.valoredo, A.valormun, A.valorcab,  A.anio, B.observa , B.citamapa, B.cvepais_actual, B.pais_actual,  B.cveedo_actual , B.edo_actual, B.cvemun_actual, B.mun_actual  ",
		"selectMasterTable" : "SELECT name FROM sqlite_master WHERE type = 'table'",
		"valDropTable" : "DROP TABLE IF EXISTS  'tabla_{#param}' ",
		"valPragmaTable" : "PRAGMA table_info ('{#param}') ",
	},

	data['datosEntrada'] ={
		"nota" : u"Se utiliza para ingresar los diferentes tipos de formatos de entrada para la información de validación",
		"msj":u"Seleccione un formato para exportar la información", 
		"tipos": [
			{ "nombre" : "Formato"      		   ,  "id" : "index"	},
			{ "nombre" : "Capas en Qgis"   		   ,  "id" : "shp"		},
		]
	},

	data['shp'] ={
		"nota" : u"",
		"msj":u"Seleccionar capa", 
		"tipos": [
			{ "nombre" : u"Capas",  "id" : "0"},
		]
	},

	data['codificacion'] ={
		"nota" : u"Principales codificaciones que se utilizan",
		"msj":u"Seleccione una codificación para continuar", 
		"tipos": [
			{ "nombre" : u"Codificación",  "id" : "index"},
			{ "nombre" : "ISO-8859-1"	,  "id" : "ISO-8859-1"},
			{ "nombre" : "ISO-8859-2"	,  "id" : "ISO-8859-2"},
			{ "nombre" : "UTF-8"		,  "id" : "UTF-8"},
			{ "nombre" : "Unicode"		,  "id" : "unicode"},
			{ "nombre" : "Latin-1"		,  "id" : "Latin-1"}
		]
	},

	data['cboxId'] ={
		"nota" : u"",
		"msj":u"Seleccione un 'ID' unico para la validación", 
		"autoSelec" : ["id_valida","idval" , "id_sig" , "id" ,  "idsig" , "idsitio", "llaveregionsitiosig", "gbifID" , "llaveejemplar"],
		"tipos": [
			{ "nombre" : u"Seleccione un id",  "id" : "index"},
		]
	},

	data['cboxPais'] ={
		"nota" : u"",
		"msj":u"Seleccione el campo que tiene el nombre del país", 
		"autoSelec" : ["PAISLIMPIO","nompais" , "country" , "nom_pais" ,  "paisoriginal" , "pais" , "nombreregionnivel1" , "countryNEW", "NIVEL0", "PAISLIMPIO"],
		"tipos": [
			{ "nombre" : u"Seleccione el país",  "id" : "index"},
		]
	},

	data['cboxcvPais'] ={
		"nota" : u"",
		"msj":u"Seleccione la clave del país", 
		"autoSelec" : ["cve3paislimpio","clave3paislimpio","cvepais", "cvpais","CVE3PAISLI"],
		"tipos": [
			{ "nombre" : u"Seleccione la clave",  "id" : "index"},
		]
	},

	data['cboxEdo'] ={
		"nota" : u"",
		"msj":u"Seleccione el campo que tiene el nombre de estado", 
		"autoSelec" : ["nomedo" , "stateprovince" , "nom_ent" ,  "estadooriginal" , "estado" , "nombreregionnivel2" , "edolimpio" , "stateNew", "NIVEL1", "NOM_EDO","EDOLIMPIO"],
		"tipos": [
			{ "nombre" : u"Seleccione el estado",  "id" : "index"},
		]
	},

	data['cboxcvEdo'] ={
		"nota" : u"",
		"msj":u"Seleccione la clave del estado", 
		"autoSelec" : ["cve5edolimpio","clave5edolimpio","cveedo", "cvedo","CVE5EDOLIM"],
		"tipos": [
			{ "nombre" : u"Seleccione la clave",  "id" : "index"},
		]
	},

	data['cboxMuni'] ={
		"nota" : u"",
		"msj":u"Seleccione el campo que tiene el nombre de municipio", 
		"autoSelec" :["nommun" , "municipality" , "nom_mun" ,  "municipiooriginal" , "municipio" , "nombreregionnivel3" , "munilimpio" , "countyNEW", "NIVEL3","MUNLIMPIO"],
		"tipos": [
			{ "nombre" : u"Seleccione el municipio",  "id" : "index"},
		]
	},

	data['cboxcvMun'] ={
		"nota" : u"",
		"msj":u"Seleccione la clave del municipio", 
		"autoSelec" : ["cve9munlimpio","clave9munlimpio","cvemun", "cvmun","CVE9MUNLIM"],
		"tipos": [
			{ "nombre" : u"Seleccione la clave",  "id" : "index"},
		]
	},

	data['cboxLat'] ={
		"nota" : u"",
		"msj":u"Seleccione el campo que tiene la latitud", 
		"autoSelec" : ["latitud" , "decimallatitude" , "latitud_ssig_7" ,  "y" , "latsitio", "latitud_ss", "latitud_pais" , "latitudconabio","latitudcon"],
		"tipos": [
			{ "nombre" : u"Seleccione la latitud",  "id" : "index"},
		]
	},

	data['cboxLong'] ={
		"nota" : u"",
		"msj":u"Seleccione el campo que tiene la longitud", 
		"autoSelec" : ["longitud" , "decimallongitude" , "longitud_ssig_7" ,  "x" , "longsitio" , "longitud_s", "longitud_pais" , "longitudconabio","longitudco"],
		"tipos": [
			{ "nombre" : u"Seleccione la longitud",  "id" : "index"},
		]
	},

	data['cboxLoc'] ={
		"nota" : u"",
		"msj":u"Seleccione el campo que tiene el nombre de la localidad\n o en su defecto seleccionar 'No aplica'", 
		"autoSelec" : 	["nomloc" , "locality" , "localidad" ,  "nombreoriginal" ],
		"tipos": [
			{ "nombre" : u"Seleccione la localidad",  "id" : "index"},
		]
	},

	data['noValidos'] ={
		"noval" : [ "nulo", "nd" , "no disponible" , "none" , "null" , "no aplica" , "", "nodata", "no  aplica" , "unknown", "no data" , "not specified" , "locality unknown" , "na"  , "(null)", "NONE OR UNKNOWN"],
		"datosDobles" : ["/", "//" , ";" , ","],
		"sinInfo" : [u'SIN INFORMACIÓN' , 'NO PROCESADO']
	},

	data['procesoVal'] ={

		"primerNivel" : [
			{
				"proceso" : "paisValMar",
				"espacial": "intersect",
				"pval": "_validoP",
				"dataBase" : "validacionpem",
			},
			{
				"proceso" : "paisValMarB",
				"espacial": "buffer",
				"pval": "_validoBP",
				"dataBase" : "validacionpem",
			},
		],
		"segundoNivel" : [
			{
				"proceso" : "muniVal",
				"espacial": "intersect",
				"pval": "_valido",
				"dataBase" : "validacionpem",
			},
			{
				"proceso" : "muniValB",
				"espacial": "buffer",
				"pval": "_validoB",
				"dataBase" : "validacionpem",
			},
		],
		"tercerNivel" : [
			{
				"proceso" : "edoVal",
				"espacial": "intersect",
				"pval": "_validoE",
				"dataBase" : "validacionpem",
			},
			{
				"proceso" : "edoValB",
				"espacial": "buffer",
				"pval": "_validoBE",
				"dataBase" : "validacionpem",
			},
		],
		"cuartoNivel" : [
			{
				"proceso" : "paisVal",
				"espacial": "intersect",
				"pval": "_validoP",
				"dataBase" : "validacionpem",
			},
			{
				"proceso" : "paisValB",
				"espacial": "buffer",
				"pval": "_validoBP",
				"dataBase" : "validacionpem",
			},
		],
		"quintoNivel" : [
			{
				"proceso" : "paisNoVal",
				"espacial": "intersect",
				"pval": "_no valido",
				"dataBase" : "validacionpem",
			},
			{
				"proceso" : "paisNoValMar",
				"espacial": "intersect",
				"pval": "_no valido",
				"dataBase" : "validacionpem",
			},

		],
		"sextoNivel" : [
			{
				"proceso" : "paisNoValW",
				"espacial": "intersect",
				"pval": "_no valido",
				"abrev" : "MX",
				"dataBase" : "validacionpem",
			},
			{
				"proceso" : "paisNoValMarW",
				"espacial": "intersect",
				"pval": "_no valido",
				"abrev" : "MX",
				"dataBase" : "validacionpem",
			},
		],
		"septimoNivel" : [
			{
				"proceso" : "faltantes",
				"espacial": "intersect",
				"pval": "_no valido",
				"abrev" : "MX",
				"dataBase" : "validacionpem",
			},
		],
	},

	json_data = json.dumps(data)
	data = json.loads(json_data)
	return data 