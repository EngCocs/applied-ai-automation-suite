distancia(guatemala, antigua, 40).
distancia(antigua, guatemala, 40).

distancia(guatemala, escuintla, 60).
distancia(escuintla, guatemala, 60).

distancia(guatemala, coban, 210).
distancia(coban, guatemala, 210).

distancia(guatemala, chiquimula, 170).
distancia(chiquimula, guatemala, 170).

distancia(guatemala, quetzaltenango, 200).
distancia(quetzaltenango, guatemala, 200).

distancia(guatemala, puerto_barrios, 300).
distancia(puerto_barrios, guatemala, 300).

distancia(guatemala, flores, 490).
distancia(flores, guatemala, 490).

distancia(antigua, escuintla, 40).
distancia(escuintla, antigua, 40).

distancia(escuintla, mazatenango, 110).
distancia(mazatenango, escuintla, 110).

distancia(mazatenango, quetzaltenango, 50).
distancia(quetzaltenango, mazatenango, 50).

distancia(quetzaltenango, huehuetenango, 90).
distancia(huehuetenango, quetzaltenango, 90).

distancia(coban, flores, 250).
distancia(flores, coban, 250).

distancia(chiquimula, puerto_barrios, 190).
distancia(puerto_barrios, chiquimula, 190).

% ===========================================================
% REGLAS LOGICAS PARA BUSQUEDA DE RUTAS
% ===========================================================

% -----------------------------------------------------------
% Regla auxiliar conectado/3
% Hace el grafo bidireccional a partir de los hechos distancia/3.
% Si existe distancia(A, B, Km), entonces conectado(A, B, Km)
% y conectado(B, A, Km) son verdaderos.
% -----------------------------------------------------------
conectado(A, B, Km) :- distancia(A, B, Km).
conectado(A, B, Km) :- distancia(B, A, Km).

% -----------------------------------------------------------
% buscar_ruta/5
% buscar_ruta(Origen, Destino, Visitados, Ruta, Distancia)
%   - Visitados: lista de nodos ya recorridos para evitar ciclos.
%   - Ruta:      lista ordenada de nodos que forman el camino.
%   - Distancia: distancia total acumulada en kilometros.
% -----------------------------------------------------------

% Caso base: Origen y Destino son vecinos directos.
buscar_ruta(Origen, Destino, Visitados, [Origen, Destino], Km) :-
    conectado(Origen, Destino, Km),
    \+ member(Destino, Visitados).

% Caso recursivo: avanzar a un nodo intermedio no visitado
% y continuar la busqueda desde ahi.
buscar_ruta(Origen, Destino, Visitados, [Origen | RestoRuta], DistanciaTotal) :-
    conectado(Origen, Intermedio, Km1),
    Intermedio \= Destino,
    \+ member(Intermedio, Visitados),
    buscar_ruta(Intermedio, Destino, [Intermedio | Visitados], RestoRuta, Km2),
    DistanciaTotal is Km1 + Km2.

% -----------------------------------------------------------
% ruta_mas_corta/4
% ruta_mas_corta(Origen, Destino, RutaOptima, DistanciaMinima)
% Encuentra la ruta con la menor distancia total entre dos ciudades.
% Usa setof para recopilar todas las rutas posibles ordenadas por
% distancia y selecciona la primera (la de menor costo).
% -----------------------------------------------------------
ruta_mas_corta(Origen, Destino, RutaOptima, DistanciaMinima) :-
    setof(
        Dist-Ruta,
        buscar_ruta(Origen, Destino, [Origen], Ruta, Dist),
        [DistanciaMinima-RutaOptima | _]
    ).

% -----------------------------------------------------------
% todas_las_rutas/3
% todas_las_rutas(Origen, Destino, ListaRutas)
% Obtiene TODAS las rutas posibles entre Origen y Destino,
% ordenadas automaticamente de menor a mayor distancia gracias
% a setof, que ordena por el primer elemento de la tupla (Dist).
% Cada elemento de ListaRutas tiene la forma Distancia-Ruta.
% -----------------------------------------------------------
todas_las_rutas(Origen, Destino, ListaRutas) :-
    setof(
        Dist-Ruta,
        buscar_ruta(Origen, Destino, [Origen], Ruta, Dist),
        ListaRutas
    ).
