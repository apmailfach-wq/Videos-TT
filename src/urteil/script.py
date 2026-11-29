"""URTEIL MAL – Folge 3: Der Saugroboter oder der Ehemann?

Dialoge 1:1 aus dem Drehbuch. Einzige dramaturgische Änderung: Dennis' erster Satz
läuft als Cold Open (Hook in Sekunde 0), danach stellt der Richter seine Frage.
Stimmen: ElevenLabs eleven_v4 (Regieanweisungen in eckigen Klammern werden nicht gesprochen).
"""

VOICES = {
    "D": ("Felix - Conversational", "5E7eLPuxPjnAWDRiuU0r"),
    "S": ("Fiona - raspy, charismatic, cheeky young", "YSsw6Xh8H4vnTOiBI2n5"),
    "R": ("Hans - Rich, Steady & Expressive", "4Xg9AicinH9mkjyX3jai"),
    "N": ("Fiete Waterkant - Natural & Witty", "kHfXYCwbOq00KgBegten"),
}

# (id, sprecher, szene, text)  – Audiodatei: build/urteil3/voice/l<id>.mp3
LINES = [
    ("01", "D", 1, "Herr Richter, bei uns zu Hause hat inzwischen ein Staubsauger mehr Rechte als ich!"),
    ("02", "R", 1, "Herr Dennis, warum verklagen Sie Ihre Ehefrau?"),
    ("03", "S", 1, "Das ist doch logisch. Der Roboter macht wenigstens seine Arbeit!"),
    ("04", "D", 1, "Ich mache auch meine Arbeit!"),
    ("05", "S", 1, "Deine Arbeit? Du meinst wohl Fernsehen, PlayStation und zwischendurch den Kühlschrank plündern!"),
    ("06", "R", 2, "Wie heißt denn das Gerät?"),
    ("07", "S", 2, "Schätzelein."),
    ("08", "D", 2, "Sehen Sie?! Mich nennt sie seit drei Jahren nur noch „Du da!“"),
    ("09", "R", 2, "Und was stört Sie daran besonders?"),
    ("10", "D", 2, "Der Roboter darf durchs Schlafzimmer fahren. Ich muss vorher um Erlaubnis fragen!"),
    ("11", "S", 2, "Der Roboter erledigt wenigstens seinen Job dort. Und du? Du kannst im Schlafzimmer nur noch schnarchen!"),
    ("12", "D", 2, "Was?! Das ist doch eine Unverschämtheit!"),
    ("13", "D", 3, "Letzte Woche hat sie dem Roboter sogar einen Kuss gegeben!"),
    ("14", "S", 3, "Der hat schließlich die ganze Wohnung sauber gemacht!"),
    ("15", "D", 3, "Und ich?"),
    ("16", "S", 3, "Du hast immerhin die Fernbedienung gefunden. Nach drei Tagen!"),
    ("17", "D", 3, "Wissen Sie, Herr Richter, wenn der Roboter irgendwo stecken bleibt, rennt sie sofort hin und rettet ihn. Wenn ich Probleme habe, sagt sie nur: „Stell dich nicht so an!“"),
    ("18", "S", 3, "Ich rette ihn, weil er nützlich ist. Bei dir ist schon nach zweieinhalb Minuten Feierabend!"),
    ("19", "D", 3, "Herr Richter … haben Sie das gehört?!"),
    ("20", "R", 4, "Und was verlangen Sie jetzt von Ihrer Ehefrau?"),
    ("21", "D", 4, "Ich verlange Gleichberechtigung! Entweder sie kümmert sich auch mal um mich oder ich ziehe aus – und nehme den Roboter mit!"),
    ("22", "S", 4, "Nimm ihn ruhig mit! Der findet wenigstens allein nach Hause!"),
    ("23", "D", 4, "Herr Richter, ich glaube, ich brauche einen Scheidungsanwalt!"),
    ("24", "R", 5, "Ich habe eine letzte Frage. Frau Sabine, wen würden Sie im Brandfall zuerst retten: Ihren Mann oder den Saugroboter?"),
    ("25", "S", 5, "Natürlich den Roboter! Der war schließlich richtig teuer!"),
    ("26", "D", 5, "Das reicht! Ich will die Scheidung!"),
    ("27", "R", 5, "Antrag abgelehnt! Sie werden ab sofort selbst den Boden wischen!"),
    ("28", "S", 5, "Und die Ecken nicht vergessen!"),
    ("29", "R", 5, "Genau! Und zwar gründlich!"),
    ("30", "N", 6, "Mal ehrlich: Wer hat bei euch zu Hause das Sagen – der Partner oder der Saugroboter? Und würdet ihr euch für euren Roboter oder euren Ehepartner entscheiden?"),
]
