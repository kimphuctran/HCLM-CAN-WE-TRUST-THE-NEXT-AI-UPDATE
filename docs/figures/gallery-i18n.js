'use strict';
(() => {
  const dictionary = {
 "Learning and decisions": [
  "Apprentissage et décisions",
  "Leren en beslissen",
  "Học tập và ra quyết định"
 ],
 "Industrial AI and control": [
  "IA industrielle et commande",
  "Industriële AI en regeltechniek",
  "AI công nghiệp và điều khiển"
 ],
 "Explainability and control charts": [
  "Explicabilité et cartes de contrôle",
  "Uitlegbaarheid en regelkaarten",
  "Khả năng giải thích và biểu đồ kiểm soát"
 ],
 "Health and smart textiles": [
  "Santé et textiles intelligents",
  "Gezondheid en slim textiel",
  "Sức khỏe và dệt may thông minh"
 ],
 "Psychology and AI cognition": [
  "Psychologie et cognition de l’IA",
  "Psychologie en AI-cognitie",
  "Tâm lý học và nhận thức AI"
 ],
 "Business analytics": [
  "Analyse de données en gestion",
  "Bedrijfsanalyse",
  "Phân tích kinh doanh"
 ],
 "AI, innovation and strategy": [
  "IA, innovation et stratégie",
  "AI, innovatie en strategie",
  "AI, đổi mới và chiến lược"
 ],
 "Cybersecurity and AI governance": [
  "Cybersécurité et gouvernance de l’IA",
  "Cyberbeveiliging en AI-governance",
  "An ninh mạng và quản trị AI"
 ],
 "32 research figures · Kim Phuc Tran": [
  "32 figures de recherche · Kim Phuc Tran",
  "32 onderzoeksfiguren · Kim Phuc Tran",
  "32 hình nghiên cứu · Kim Phuc Tran"
 ],
 "Interactive gallery": [
  "Galerie interactive",
  "Interactieve galerij",
  "Thư viện tương tác"
 ],
 "Research in 32 figures": [
  "La recherche en 32 figures",
  "Onderzoek in 32 figuren",
  "Nghiên cứu qua 32 hình minh họa"
 ],
 "ERP application": [
  "Application ERP",
  "ERP-toepassing",
  "Ứng dụng ERP"
 ],
 "How to read this figure": [
  "Comment lire cette figure",
  "Zo leest u deze figuur",
  "Cách đọc hình"
 ],
 "Interactive view": [
  "Vue interactive",
  "Interactieve weergave",
  "Xem tương tác"
 ],
 "Open lab ↗": [
  "Ouvrir le labo ↗",
  "Open het lab ↗",
  "Mở thí nghiệm ↗"
 ],
 "Source ↗": [
  "Source ↗",
  "Bron ↗",
  "Nguồn ↗"
 ],
 "Topics ↑": [
  "Thèmes ↑",
  "Thema’s ↑",
  "Chủ đề ↑"
 ],
 "HCLM preprint ↗": [
  "Prépublication HCLM ↗",
  "HCLM-preprint ↗",
  "Bản thảo HCLM ↗"
 ],
 "ERP dashboard": [
  "Tableau de bord ERP",
  "ERP-dashboard",
  "Bảng điều khiển ERP"
 ],
 "Code and results": [
  "Code et résultats",
  "Code en resultaten",
  "Mã và kết quả"
 ],
 "Research overview": [
  "Vue d’ensemble",
  "Onderzoeksoverzicht",
  "Tổng quan nghiên cứu"
 ],
 "Browse topics": [
  "Parcourir les thèmes",
  "Thema’s bekijken",
  "Duyệt chủ đề"
 ],
 "Research in figures · Kim Phuc Tran": [
  "La recherche en images · Kim Phuc Tran",
  "Onderzoek in beeld · Kim Phuc Tran",
  "Nghiên cứu qua hình ảnh · Kim Phuc Tran"
 ],
 "Research in figures": [
  "La recherche en images",
  "Onderzoek in beeld",
  "Nghiên cứu qua hình ảnh"
 ],
 "View all 32": [
  "Les 32 figures",
  "Alle 32 figuren",
  "Xem cả 32 hình"
 ],
 "What teams learn changes what they measure and when they intervene.": [
  "L’expérience des équipes modifie ce qu’elles mesurent et le moment où elles interviennent.",
  "Wat teams leren verandert wat ze meten en wanneer ze ingrijpen.",
  "Những gì nhóm học được sẽ thay đổi cách chọn đại lượng đo và thời điểm can thiệp."
 ],
 "Open ERP demo": [
  "Démo ERP",
  "ERP-demo",
  "Mô phỏng ERP"
 ],
 "All figures ↗": [
  "Toutes les figures ↗",
  "Alle figuren ↗",
  "Tất cả các hình ↗"
 ],
 "Full view ↗": [
  "Plein écran ↗",
  "Volledige weergave ↗",
  "Xem đầy đủ ↗"
 ],
 "Download": [
  "Télécharger",
  "Downloaden",
  "Tải xuống"
 ],
 "← Back to ERP figure": [
  "← Retour à la figure ERP",
  "← Terug naar de ERP-figuur",
  "← Quay lại hình ERP"
 ],
 "Previous figure": [
  "Figure précédente",
  "Vorige figuur",
  "Hình trước"
 ],
 "Next figure": [
  "Figure suivante",
  "Volgende figuur",
  "Hình tiếp theo"
 ],
 "ERP payment review dashboard": [
  "Suivi des paiements ERP",
  "Dashboard voor ERP-betalingen",
  "Bảng rà soát thanh toán ERP"
 ],
 "Research figures": [
  "Figures de recherche",
  "Onderzoeksfiguren",
  "Hình minh họa nghiên cứu"
 ],
 "Choose a research figure": [
  "Choisir une figure",
  "Kies een figuur",
  "Chọn hình"
 ],
 "ERP payment review": [
  "Contrôle des paiements ERP",
  "Controle van ERP-betalingen",
  "Rà soát thanh toán ERP"
 ],
 "How can AI improve decisions under uncertainty while people and organisations retain the judgement and authority to change course?": [
  "Comment l’IA peut-elle améliorer les décisions dans l’incertitude tout en laissant aux personnes et aux organisations la capacité de juger et de changer de cap ?",
  "Hoe kan AI beslissingen onder onzekerheid verbeteren terwijl mensen en organisaties zelf kunnen oordelen en bijsturen?",
  "Làm sao để AI cải thiện quyết định trong điều kiện bất định mà con người và tổ chức vẫn giữ khả năng phán đoán và quyền đổi hướng?"
 ],
 "Language": [
  "Langue",
  "Taal",
  "Ngôn ngữ"
 ],
 "Research interests": [
  "Axes de recherche",
  "Onderzoeksgebieden",
  "Hướng nghiên cứu"
 ],
 "Research overview · Kim Phuc Tran": [
  "Vue d’ensemble · Kim Phuc Tran",
  "Onderzoeksoverzicht · Kim Phuc Tran",
  "Tổng quan nghiên cứu · Kim Phuc Tran"
 ],
 "Kim Phuc Tran · Research programme": [
  "Kim Phuc Tran · Programme de recherche",
  "Kim Phuc Tran · Onderzoeksprogramma",
  "Kim Phuc Tran · Chương trình nghiên cứu"
 ],
 "Open lab": [
  "Ouvrir le labo",
  "Open het lab",
  "Mở thí nghiệm"
 ],
 "Preprint ↗": [
  "Prépublication ↗",
  "Preprint ↗",
  "Bản thảo ↗"
 ],
 "Figure": [
  "Figure",
  "Figuur",
  "Hình"
 ],
 "Original explanation in English": [
  "Explication originale en anglais",
  "Oorspronkelijke uitleg in het Engels",
  "Giải thích gốc bằng tiếng Anh"
 ],
 "AI for business, innovation and strategy": [
  "IA pour les entreprises, l’innovation et la stratégie",
  "AI voor ondernemingen, innovatie en strategie",
  "AI cho kinh doanh, đổi mới sáng tạo và chiến lược"
 ],
 "Human-centred AI for knowledge discovery and collective learning": [
  "IA centrée sur l’humain pour la découverte de connaissances et l’apprentissage collectif",
  "Mensgerichte AI voor kennisontdekking en collectief leren",
  "AI lấy con người làm trung tâm trong khám phá tri thức và học hỏi tập thể"
 ],
 "Industrial AI, decision intelligence and reliable systems": [
  "IA industrielle, aide à la décision et systèmes fiables",
  "Industriële AI, beslissingsondersteuning en betrouwbare systemen",
  "AI công nghiệp, hỗ trợ ra quyết định và hệ thống đáng tin cậy"
 ],
 "Business, innovation and strategy": [
  "Entreprises, innovation et stratégie",
  "Ondernemerschap, innovatie en strategie",
  "Kinh doanh, đổi mới sáng tạo và chiến lược"
 ],
 "Knowledge discovery and collective learning": [
  "Découverte de connaissances et apprentissage collectif",
  "Kennisontdekking en collectief leren",
  "Khám phá tri thức và học hỏi tập thể"
 ],
 "Industrial AI and reliable systems": [
  "IA industrielle et systèmes fiables",
  "Industriële AI en betrouwbare systemen",
  "AI công nghiệp và hệ thống đáng tin cậy"
 ],
 "When should a firm scale an AI pilot?": [
  "Quand une entreprise devrait-elle déployer un projet pilote d’IA à grande échelle ?",
  "Wanneer moet een bedrijf een AI-proefproject uitbreiden?",
  "Khi nào doanh nghiệp nên mở rộng một dự án AI thí điểm?"
 ],
 "What evidence would change a team’s mind?": [
  "Quelles données feraient changer une équipe d’avis ?",
  "Welk bewijs zou een team van mening doen veranderen?",
  "Bằng chứng nào sẽ khiến một nhóm thay đổi nhận định?"
 ],
 "When should an alarm stop production?": [
  "Quand une alerte justifie-t-elle un arrêt de la production ?",
  "Wanneer moet een alarm de productie stilleggen?",
  "Khi nào cần dừng sản xuất sau một cảnh báo?"
 ],
 "Compare the value of expanding now with the value of waiting for better evidence.": [
  "Comparer les bénéfices d’un déploiement immédiat à ceux d’une attente qui permettrait de mieux évaluer les résultats.",
  "Vergelijk de waarde van direct uitbreiden met die van wachten op overtuigender bewijs.",
  "So sánh lợi ích của việc mở rộng ngay với lợi ích của việc chờ thêm bằng chứng."
 ],
 "Use domain expertise to test rival explanations and share what the team learns.": [
  "S’appuyer sur l’expertise métier pour tester des hypothèses concurrentes et partager les enseignements de l’équipe.",
  "Gebruik vakkennis om concurrerende verklaringen te toetsen en deel wat het team leert.",
  "Dùng tri thức chuyên môn để kiểm chứng các giả thuyết cạnh tranh và chia sẻ điều cả nhóm học được."
 ],
 "Trace the alert to its source and weigh the cost of a missed fault against a shutdown.": [
  "Remonter à l’origine de l’alerte et comparer le coût d’une défaillance non détectée à celui d’un arrêt.",
  "Ga na wat het alarm veroorzaakte en weeg de kosten van een gemist defect af tegen die van een productiestop.",
  "Truy tìm nguồn gốc cảnh báo và so sánh chi phí bỏ sót sự cố với chi phí dừng sản xuất."
 ],
 "Explore three research areas in 32 figures on AI for business, human-centred learning and reliable industrial systems.": [
  "Découvrez trois axes de recherche en 32 figures sur l’IA en entreprise, l’apprentissage centré sur l’humain et les systèmes industriels fiables.",
  "Ontdek drie onderzoekslijnen in 32 figuren over AI voor bedrijven, mensgericht leren en betrouwbare industriële systemen.",
  "Khám phá ba trục nghiên cứu qua 32 hình về AI trong kinh doanh, học tập lấy con người làm trung tâm và hệ thống công nghiệp đáng tin cậy."
 ],
 "Three research areas": [
  "Trois axes de recherche",
  "Drie onderzoekslijnen",
  "Ba trục nghiên cứu"
 ],
 "Explore the three research areas": [
  "Explorer les trois axes de recherche",
  "Verken de drie onderzoekslijnen",
  "Khám phá ba trục nghiên cứu"
 ],
 "Select a research area to read about the work, or choose a figure to explore the evidence.": [
  "Sélectionnez un axe pour découvrir les travaux ou une figure pour examiner les résultats.",
  "Kies een onderzoekslijn om meer te lezen of een figuur om de resultaten te bekijken.",
  "Chọn một trục để đọc về các nghiên cứu hoặc chọn một hình để xem bằng chứng."
 ],
 "A firm is considering extending an AI pilot to a second factory. Would fewer false alarms justify the investment? Engineers can test whether the same signals still indicate a fault. Teams can then decide which findings transfer to the second site and which decisions need local review.": [
  "Une entreprise envisage d’étendre un projet pilote d’IA à une deuxième usine. Une réduction des fausses alertes justifierait-elle l’investissement ? Les ingénieurs peuvent vérifier si les mêmes signaux indiquent toujours une défaillance. Les équipes peuvent alors décider quelles conclusions restent valables sur le second site et quelles décisions exigent une vérification locale.",
  "Een bedrijf overweegt een AI-proefproject in een tweede fabriek in te voeren. Rechtvaardigen minder valse alarmen de investering? Ingenieurs kunnen toetsen of dezelfde signalen nog op een storing wijzen. De teams kunnen dan beoordelen welke bevindingen ook in de tweede fabriek gelden en welke beslissingen lokaal moeten worden herzien.",
  "Một doanh nghiệp đang cân nhắc mở rộng dự án AI thí điểm sang nhà máy thứ hai. Giảm báo động giả có đủ để đầu tư hay không? Kỹ sư có thể kiểm tra xem các tín hiệu cũ có còn báo hiệu sự cố. Từ đó, các nhóm xác định kết luận nào vẫn đúng ở nhà máy mới và quyết định nào cần được xem xét tại chỗ."
 ],
 "8 figures": [
  "8 figures",
  "8 figuren",
  "8 hình"
 ],
 "11 figures": [
  "11 figures",
  "11 figuren",
  "11 hình"
 ],
 "13 figures": [
  "13 figures",
  "13 figuren",
  "13 hình"
 ]
};
  const cards = {
 "hclm": [
  [
   "HCLM · Décision",
   "Quand accepter une mise à jour du modèle ?",
   "Les humains fixent les objectifs et les limites de risque. Si une seule condition échoue, le modèle reste inchangé.",
   "Vérifiez les quatre seuils ensemble. Il faut conserver au moins 35 % du progrès local, réduire l’entropie au taux demandé de 0,05, respecter le budget de 0,90 et limiter le risque à 0,24."
  ],
  [
   "HCLM · Beslissing",
   "Wanneer mag het model een wijziging aanvaarden?",
   "Mensen bepalen doelen en risicogrenzen. Als één voorwaarde niet is vervuld, blijft het model ongewijzigd.",
   "Controleer alle voorwaarden tegelijk. Behoud minstens 35% van de lokale vooruitgang, verlaag de entropie met de vereiste snelheid van 0,05 en bewaak het budget van 0,90 en de risicogrens van 0,24."
  ],
  [
   "HCLM · Quyết định",
   "Khi nào mô hình nên chấp nhận cập nhật?",
   "Con người đặt mục tiêu và giới hạn rủi ro. Nếu một điều kiện không đạt, mô hình giữ nguyên.",
   "Kiểm tra đồng thời bốn điều kiện. Giữ ít nhất 35% tiến bộ cục bộ, giảm entropy với tốc độ yêu cầu 0,05, tuân thủ ngân sách 0,90 và giới hạn rủi ro 0,24."
  ]
 ],
 "feasibility": [
  [
   "HCLM · Faisabilité",
   "Pourquoi la septième mise à jour est-elle bloquée ?",
   "Le risque reste sous le plafond. Pourtant, aucune étape autorisée ne réduit l’entropie assez vite.",
   "Au sixième essai, le risque passe de 0,1094 à 0,1438. Au septième, comparez le taux maximal de baisse d’entropie au taux exigé."
  ],
  [
   "HCLM · Haalbaarheid",
   "Waarom stopt de zevende aanpassing?",
   "Het risico blijft onder de grens. Toch kan geen toegestane stap de entropie snel genoeg verlagen.",
   "Bij poging zes stijgt het risico van 0,1094 naar 0,1438. Vergelijk bij poging zeven de maximaal haalbare dalingssnelheid van de entropie met de vereiste snelheid."
  ],
  [
   "HCLM · Tính khả thi",
   "Vì sao lần cập nhật thứ bảy bị chặn?",
   "Rủi ro vẫn dưới ngưỡng, nhưng không có bước nào được phép làm giảm entropy đủ nhanh.",
   "Ở lần sáu, rủi ro tăng từ 0,1094 lên 0,1438. Ở lần bảy, so sánh tốc độ giảm entropy tối đa đạt được với tốc độ yêu cầu."
  ]
 ],
 "sovereignty": [
  [
   "Souveraineté en IA",
   "Une équipe peut-elle agir sur ce qu’elle apprend ?",
   "Partager les procédures aide. Pour en changer, il faut aussi en avoir le pouvoir et disposer d’une solution de rechange opérationnelle.",
   "Les réseaux partent de quatre procédures et perdent chaque mois 5 % de leur capacité. Comparez les effets de la conservation des acquis et de leur diffusion."
  ],
  [
   "AI-soevereiniteit",
   "Kan een team handelen naar wat het leert?",
   "Procedures delen helpt. Om over te stappen heeft het team ook beslissingsbevoegdheid en een werkend alternatief nodig.",
   "Beide netwerken starten met vier procedures en verliezen maandelijks 5% van hun capaciteit. Vergelijk het effect van het bewaren en delen van kennis."
  ],
  [
   "Chủ quyền AI",
   "Nhóm có thể hành động dựa trên điều đã học không?",
   "Chia sẻ quy trình có ích. Muốn chuyển đổi, nhóm còn cần thẩm quyền và một phương án thay thế hoạt động được.",
   "Hai mạng cùng xuất phát với bốn quy trình và mất 5% năng lực mỗi tháng. Hãy so sánh ảnh hưởng của việc lưu giữ và chia sẻ kiến thức."
  ]
 ],
 "co-adaptation": [
  [
   "Co-adaptation humain–IA",
   "Que reste-t-il à l’apprenant une fois l’IA retirée ?",
   "Quand les apprenants reviennent sans IA, la pratique guidée conserve une avance simulée de 22,44 points de pourcentage.",
   "Dans la simulation, la probabilité d’essayer seul passe de 20 % à 85 % et l’oubli quotidien est de 2 %. L’écart dépend de ces hypothèses."
  ],
  [
   "Wederzijdse aanpassing mens–AI",
   "Wat kan de cursist nog zonder AI?",
   "Wanneer cursisten zonder AI terugkeren, levert begeleid oefenen in de simulatie een voorsprong van 22,44 procentpunt op.",
   "In de simulatie stijgt de kans om eerst zelf te proberen van 20% naar 85%. Het dagelijkse verval is 2%. Het verschil hangt af van die aannames."
  ],
  [
   "Đồng thích nghi giữa người và AI",
   "Người học giữ được kỹ năng gì khi không còn AI?",
   "Khi người học quay lại làm bài không có AI, nhóm thực hành có hướng dẫn dẫn trước 22,44 điểm phần trăm trong mô phỏng.",
   "Mô phỏng tăng xác suất tự thử trước từ 20% lên 85%, với mức suy giảm 2% mỗi ngày. Chênh lệch phụ thuộc các giả định này."
  ]
 ],
 "adaptive": [
  [
   "Intelligence adaptative",
   "Quand vaut-il la peine d’utiliser la caméra ?",
   "L’autotest de la caméra réduit le coût attendu de 25,00 à 17,82 points par colis.",
   "Un colis sur quatre suit un second itinéraire. Pour chaque signal de la caméra, retenez l’action la moins chère et pondérez son coût par la probabilité du signal."
  ],
  [
   "Adaptieve intelligentie",
   "Wanneer loont het om de camera te gebruiken?",
   "Een zelftest van de camera verlaagt de verwachte kosten per pakket van 25,00 naar 17,82 punten.",
   "Eén op de vier pakketten moet via een tweede route. Kies per camerasignaal de goedkoopste actie en weeg de kosten met de kans op dat signaal."
  ],
  [
   "Trí tuệ thích ứng",
   "Khi nào nên dùng camera?",
   "Camera tự kiểm tra giúp giảm chi phí kỳ vọng từ 25,00 xuống 17,82 điểm mỗi kiện hàng.",
   "Một trong bốn kiện đi theo tuyến thứ hai. Với mỗi tín hiệu camera, chọn hành động ít tốn kém nhất rồi nhân chi phí với xác suất tín hiệu đó."
  ]
 ],
 "task-relative": [
  [
   "Intelligence relative à la tâche",
   "Que masquent les taux de réussite séparés ?",
   "Les observations appariées ramènent la borne supérieure du coût attendu sous le coût du contrôle manuel.",
   "Une pièce équilibrée choisit l’inspecteur. À droite, la borne unilatérale à 95 % sur les désaccords sert à borner le coût attendu, avec un décalage de distribution de 0,36 nat."
  ],
  [
   "Taakgebonden intelligentie",
   "Wat missen afzonderlijke nauwkeurigheidscijfers?",
   "Met gepaarde waarnemingen daalt de bovengrens voor de verwachte kosten tot onder de kosten van handmatige controle.",
   "Een eerlijke munt kiest de inspecteur. Rechts zien we een grens voor de verwachte kosten bij een verdelingsverschuiving van 0,36 nat en een eenzijdige 95%-grens voor onenigheid."
  ],
  [
   "Trí tuệ theo nhiệm vụ",
   "Các tỷ lệ chính xác riêng lẻ bỏ sót điều gì?",
   "Dữ liệu ghép cặp đưa cận trên của chi phí kỳ vọng xuống dưới chi phí kiểm tra thủ công.",
   "Tung đồng xu cân đối để chọn người kiểm tra. Hình phải dùng cận một phía 95% về bất đồng cùng mức dịch chuyển phân phối 0,36 nat để chặn chi phí kỳ vọng."
  ]
 ],
 "tex-know": [
  [
   "TEX-KNOW · Contrôle textile",
   "Les mêmes 403 erreurs peuvent-elles changer la décision ?",
   "Les prédictions de l’équipe de tricotage restent identiques. Une règle d’accès modifie les décisions antérieures qu’elle doit préserver.",
   "La structure doit être consultée avant le fil. Comparez la reprise des décisions passées au recalcul de la stratégie gloutonne. Seule la première comparaison respecte aussi la limite de 2 %."
  ],
  [
   "TEX-KNOW · Textielinspectie",
   "Kunnen dezelfde 403 fouten tot een ander besluit leiden?",
   "De voorspellingen van het breiteam blijven gelijk. Een nieuwe toegangsregel verandert welke eerdere beslissingen behouden moeten blijven.",
   "Eerst moet de structuur worden geraadpleegd, dan het garen. Vergelijk het herhalen van eerdere beslissingen met een opnieuw berekende greedystrategie. Alleen de eerste vergelijking voldoet ook aan de grens van 2%."
  ],
  [
   "TEX-KNOW · Kiểm tra dệt may",
   "Cùng 403 lỗi có thể dẫn tới quyết định khác không?",
   "Nhóm kiểm tra dệt kim giữ nguyên dự đoán. Quy định truy cập mới làm thay đổi những quyết định đúng trước đây mà nhóm cần bảo vệ.",
   "Phải xem cấu trúc trước sợi. So sánh việc dùng lại quyết định cũ với tính lại chính sách tham lam. Chỉ phép so sánh thứ nhất đồng thời đạt giới hạn 2%."
  ]
 ],
 "mipst-know": [
  [
   "MIPST-KNOW · Tests séquentiels",
   "Que valent les observations par paires ?",
   "Dans le modèle structuré à 60 tests, les paires abaissent de 8,73 % à 2,72 % le taux minimal de décisions correctes perdues dans le pire cas.",
   "MIPST signifie Multi-Incumbent Protection in Sequential Testing. KNOW abrège le mot anglais knowledge et désigne ce que l’on sait de la dépendance entre les résultats des tests. Le logiciel s’appelle MIPST-KNOW. Ici, le budget reste fixé à quatre crédits. Les observations par paires précisent dans quelle mesure les erreurs coïncident et ramènent le taux maximal de décisions correctes perdues sous 4 %. Pour les six contraintes, deux réductions exactes font passer le programme linéaire de 9 741 à 4 685 variables. Si la loi jointe reste inconnue au moment du choix, la perte optimale dans le pire cas peut être multipliée par le nombre de procédures, même si elles utilisent des tests disjoints. Sur huit situations d’évaluation, le taux maximal moyen atteint 8,07 % avec la planification robuste et 9,54 % avec le même objectif sous la loi jointe empirique. La politique robuste respecte les six exigences dans trois situations."
  ],
  [
   "MIPST-KNOW · Sequentieel testen",
   "Hoeveel zijn gepaarde waarnemingen waard?",
   "In een gestructureerd model met 60 tests verlaagt registratie per paar het minimale verlies van juiste beslissingen in het slechtste geval van 8,73% naar 2,72%.",
   "MIPST staat voor Multi-Incumbent Protection in Sequential Testing. KNOW verwijst naar kennis van de samenhang tussen testuitslagen. De software heet MIPST-KNOW. Het budget blijft vier eenheden. Gepaarde waarnemingen geven meer informatie over de overlap tussen fouten. Daardoor daalt het hoogste verliespercentage tot onder 4%. Voor de zes voorwaarden brengen twee exacte vereenvoudigingen het aantal variabelen in het lineaire programma terug van 9.741 naar 4.685. Als de gezamenlijke verdeling bij de keuze van de strategie nog onbekend is, kan het kleinst haalbare verlies in het slechtste geval toenemen met een factor gelijk aan het aantal procedures, zelfs als ze geen tests delen. In acht evaluaties bedroeg het hoogste verliespercentage gemiddeld 8,07% bij robuuste planning en 9,54% bij dezelfde doelstelling onder de empirische gezamenlijke verdeling. De robuuste strategie voldeed in drie evaluaties aan alle zes voorwaarden."
  ],
  [
   "MIPST-KNOW · Thử nghiệm tuần tự",
   "Quan sát ghép cặp có giá trị bao nhiêu?",
   "Trong mô hình có cấu trúc gồm 60 phép thử, ghi nhận theo cặp giúp hạ tỷ lệ mất quyết định đúng tối thiểu trong trường hợp xấu nhất từ 8,73% xuống 2,72%.",
   "MIPST viết tắt của Multi-Incumbent Protection in Sequential Testing. KNOW rút gọn từ knowledge, chỉ những gì đã biết về quan hệ phụ thuộc giữa các kết quả đo. Phần mềm có tên MIPST-KNOW. Với cùng ngân sách bốn đơn vị, dữ liệu ghép cặp giúp xác định rõ hơn mức độ trùng nhau giữa các lỗi và hạ tỷ lệ mất quyết định đúng cao nhất xuống dưới 4%. Với sáu ràng buộc, hai phép rút gọn chính xác giảm số biến quy hoạch tuyến tính từ 9.741 còn 4.685. Với m quy trình cũ, chọn chính sách trước khi biết phân phối đồng thời có thể làm mức tổn hại tối ưu trong trường hợp xấu nhất tăng gấp m lần, ngay cả khi các quy trình dùng các tập phép thử rời nhau. Lấy trung bình trên tám môi trường, tỷ lệ mất quyết định đúng cao nhất là 8,07% với thiết kế bền vững và 9,54% khi tối ưu cùng mục tiêu theo phân phối đồng thời thực nghiệm. Chính sách bền vững đạt cả sáu yêu cầu ở ba môi trường."
  ]
 ],
 "anomaly": [
  [
   "Anomalies explicables",
   "Pourquoi contrôler un moteur à 57 °C ?",
   "À 40 % de charge, le moteur devrait être moins chaud. Deux écarts combinés déclenchent un contrôle.",
   "À cette charge, les valeurs attendues sont 52 °C et 1,40 mm/s. Divisez les écarts par 2 °C et 0,25 mm/s puis élevez-les au carré. La cause reste à diagnostiquer."
  ],
  [
   "Uitlegbare anomalieën",
   "Waarom een motor van 57 °C controleren?",
   "Bij 40% belasting hoort de motor koeler te zijn. Twee afwijkingen samen geven aanleiding tot controle.",
   "Bij deze belasting verwachten we 52 °C en 1,40 mm/s. Deel de afwijkingen door 2 °C en 0,25 mm/s en kwadrateer ze. De oorzaak moet nog worden onderzocht."
  ],
  [
   "Bất thường có thể giải thích",
   "Vì sao cần kiểm tra động cơ ở 57 °C?",
   "Ở mức tải 40%, động cơ đáng lẽ mát hơn. Hai sai lệch kết hợp dẫn đến yêu cầu kiểm tra.",
   "Ở tải này, số đo kỳ vọng là 52 °C và 1,40 mm/s. Chia sai lệch lần lượt cho 2 °C và 0,25 mm/s rồi bình phương. Kỹ sư vẫn cần xác định nguyên nhân."
  ]
 ],
 "federated": [
  [
   "Apprentissage fédéré",
   "La prévision reste-t-elle valable dans une usine plus chaude ?",
   "Les deux modèles apprennent de façon fédérée. La prise en compte du transfert thermique réduit l’erreur dans les deux essais.",
   "Trois sites partagent les produits croisés calculés sur 36, 48 et 60 mesures. Le quatrième teste le modèle sur 80 mesures. Repérez le rôle de l’écart de température entre la machine et son environnement."
  ],
  [
   "Federaal leren",
   "Werkt de voorspelling ook in een warmere fabriek?",
   "Beide modellen gebruiken federaal leren. Door warmteoverdracht mee te nemen daalt de fout in beide tests.",
   "Drie locaties delen kruisproducten van 36, 48 en 60 waarnemingen. De vierde test op 80 waarnemingen. Let op het verschil tussen machine- en omgevingstemperatuur."
  ],
  [
   "Học liên kết",
   "Dự báo có còn đúng ở nhà máy nóng hơn?",
   "Cả hai mô hình đều học liên kết. Bổ sung cơ chế truyền nhiệt giúp giảm sai số trong cả hai phép thử.",
   "Ba cơ sở chia sẻ tích chéo từ 36, 48 và 60 quan sát. Cơ sở thứ tư dùng 80 quan sát để kiểm tra. Chú ý chênh lệch nhiệt độ giữa máy và môi trường."
  ]
 ],
 "supplier": [
  [
   "Choix du fournisseur d’IA",
   "Et si les six laboratoires gardaient leur fournisseur d’IA ?",
   "La remise de 42 000 € coûte davantage à l’État lorsqu’il détient des parts du fournisseur.",
   "La préparation coûte 30 000 € par laboratoire. Additionnez les six subventions de 60 % et les 12 000 € de maintien d’une alternative. Distinguez dépenses publiques et bénéfice social."
  ],
  [
   "Keuze van AI-leverancier",
   "Wat als alle zes labs hun AI-leverancier behouden?",
   "De korting van € 42.000 kost de overheid meer als ze aandelen in de leverancier bezit.",
   "Voorbereiding kost € 30.000 per lab. Tel de zes subsidies van 60% en € 12.000 voor een alternatief op. Onderscheid het overheidsbudget van de maatschappelijke baten."
  ],
  [
   "Chọn nhà cung cấp AI",
   "Nếu cả sáu phòng thí nghiệm giữ nhà cung cấp AI thì sao?",
   "Khoản giảm giá 42.000 € khiến nhà nước tốn nhiều hơn khi nắm cổ phần của nhà cung cấp.",
   "Chuẩn bị chuyển đổi tốn 30.000 € mỗi phòng. Cộng sáu khoản hỗ trợ 60% và 12.000 € để giữ phương án khác. Cần phân biệt chi ngân sách và lợi ích xã hội."
  ]
 ],
 "digital-control": [
  [
   "Commande numérique",
   "Un budget accru peut-il compenser l’absence d’une commande ?",
   "Élargir la plage des commandes entières ne donne aucune valeur dans [0,2  ; 0,6]. Un pas plus fin le permet.",
   "À x = −2, cherchez une commande admissible sur la grille entière, puis sur la grille de pas 0,5. Comparez les cercles aux rectangles autorisés."
  ],
  [
   "Digitale regeling",
   "Kan een ruimer budget een ontbrekende stuurwaarde opvangen?",
   "Een groter bereik van gehele stuurwaarden levert nog geen waarde tussen 0,2 en 0,6 op. Een fijner rooster wel.",
   "Zoek bij x = −2 een toegestane stuurwaarde op het gehele rooster en vervolgens bij een stap van 0,5. Vergelijk de cirkels met de toegestane rechthoeken."
  ],
  [
   "Điều khiển số",
   "Tăng ngân sách có bù được một lệnh điều khiển bị thiếu?",
   "Mở rộng dải lệnh nguyên vẫn không cho lệnh nào từ 0,2 đến 0,6. Chia lưới mịn hơn thì có.",
   "Tại x = −2, tìm lệnh khả thi trên lưới nguyên rồi trên lưới bước 0,5. Đối chiếu các vòng tròn với vùng chữ nhật cho phép."
  ]
 ],
 "xai-design": [
  [
   "IA explicable par conception",
   "Peut-on reconstituer une alerte à partir de ses composantes ?",
   "Les termes du modèle permettent de recalculer le score. Il dépasse le seuil d’alerte de 0,0529.",
   "Additionnez les contributions des cinq signaux et de leurs dix paires. Évitez de compter deux fois la relation entre les commandes passées et les expéditions actuelles."
  ],
  [
   "Uitlegbare AI vanaf het ontwerp",
   "Kunnen we een alarm uit de onderdelen reconstrueren?",
   "De termen van het model leveren samen de score op. Die ligt 0,0529 boven de alarmgrens.",
   "Tel de bijdragen van vijf signalen en tien paren op. Tel het verband tussen eerdere bestellingen en huidige verzendingen maar één keer."
  ],
  [
   "AI giải thích được từ thiết kế",
   "Có thể dựng lại cảnh báo từ từng thành phần không?",
   "Các số hạng của mô hình tái tạo đúng điểm số. Điểm này vượt ngưỡng cảnh báo 0,0529.",
   "Cộng đóng góp của năm tín hiệu và mười cặp. Tránh tính hai lần quan hệ giữa đơn hàng trước và lô giao hiện tại."
  ]
 ],
 "ml-charts": [
  [
   "Cartes de contrôle · Détection",
   "Comment apprendre une limite d’alerte à partir des données ?",
   "L’alerte se déclenche quand un point lissé sort de la région apprise.",
   "La MEWMA conserve l’information passée. La méthode SVDD apprend une frontière à partir des données sous contrôle. Suivez le point lissé par rapport à cette frontière."
  ],
  [
   "Regelkaarten · Detectie",
   "Hoe leert een regelkaart de alarmgrens?",
   "Een afgevlakt punt buiten het geleerde gebied veroorzaakt een alarm.",
   "MEWMA bewaart informatie uit het verleden. SVDD leert een grens uit beheerste waarnemingen. Volg het afgevlakte punt ten opzichte van die grens."
  ],
  [
   "Biểu đồ kiểm soát · Phát hiện",
   "Biểu đồ học giới hạn cảnh báo bằng cách nào?",
   "Cảnh báo xuất hiện khi điểm đã làm trơn nằm ngoài vùng học được.",
   "MEWMA lưu thông tin quá khứ. SVDD học ranh giới từ dữ liệu trong kiểm soát. Theo dõi vị trí điểm đã làm trơn so với ranh giới."
  ]
 ],
 "chart-diagnosis": [
  [
   "Cartes de contrôle · Diagnostic",
   "Quelle proportion a déclenché l’alerte ?",
   "La carte signale un changement. Un réseau récurrent aide à déterminer quelle proportion examiner.",
   "Les parts de production viennent de cinq États américains. La carte MEWMA suit la composition et le réseau récurrent aide à interpréter l’alerte."
  ],
  [
   "Regelkaarten · Diagnose",
   "Welk aandeel veroorzaakte het alarm?",
   "De regelkaart signaleert een verschuiving. Een recurrent netwerk helpt bepalen welk aandeel onderzocht moet worden.",
   "De productieaandelen komen uit vijf Amerikaanse staten. De MEWMA-kaart volgt de samenstelling en het recurrente netwerk helpt het alarm te duiden."
  ],
  [
   "Biểu đồ kiểm soát · Chẩn đoán",
   "Tỷ trọng nào kích hoạt cảnh báo?",
   "Biểu đồ báo hiệu sự dịch chuyển. Mạng nơ-ron hồi quy giúp xác định tỷ trọng cần kiểm tra.",
   "Tỷ trọng sản xuất thuộc năm bang của Hoa Kỳ. Biểu đồ MEWMA theo dõi thành phần, mạng hồi quy hỗ trợ diễn giải cảnh báo."
  ]
 ],
 "chart-selection": [
  [
   "Cartes de contrôle · Sélection",
   "Quelles exécutions faut-il réexaminer ?",
   "Une stratégie sélective réserve des contrôles aux essais qui éclairent les prochains choix de carte.",
   "Une revue peut modifier la croyance sur le régime de fonctionnement. Les stratégies sont comparées sur les mêmes 100 campagnes pour chacune des cinq tâches simulées."
  ],
  [
   "Regelkaarten · Selectie",
   "Welke reeksen moeten we opnieuw beoordelen?",
   "Een selectieve strategie kan controles bewaren voor reeksen die latere kaartkeuzes verbeteren.",
   "Een controle kan de inschatting van de bedrijfstoestand veranderen. Per gesimuleerde taak worden de strategieën op dezelfde 100 campagnes vergeleken. Er zijn vijf taken."
  ],
  [
   "Biểu đồ kiểm soát · Lựa chọn",
   "Cần rà soát những lượt chạy nào?",
   "Chiến lược có chọn lọc có thể dành ngân sách rà soát cho lượt chạy giúp ích cho việc chọn biểu đồ sau này.",
   "Rà soát có thể thay đổi nhận định về chế độ vận hành. Mỗi chiến lược được so sánh trên cùng 100 chiến dịch cho từng nhiệm vụ trong năm nhiệm vụ mô phỏng."
  ]
 ],
 "smart-health": [
  [
   "Santé numérique · ECG",
   "Quelle partie de l’ECG mérite un examen ?",
   "La fenêtre en évidence indique où le modèle a eu le plus de mal à reconstruire le signal.",
   "Le Transformer fédéré apprend sur des enregistrements locaux. SVDD délimite les erreurs de reconstruction habituelles. La zone mise en évidence guide la lecture du signal."
  ],
  [
   "Digitale zorg · ECG",
   "Welk deel van het ECG verdient aandacht?",
   "Het gemarkeerde venster laat zien waar het model het signaal het moeilijkst kon reconstrueren.",
   "De federale Transformer leert uit lokale registraties. SVDD bakent de gebruikelijke reconstructiefouten af. Het gemarkeerde gebied helpt bij de beoordeling van het signaal."
  ],
  [
   "Y tế thông minh · ECG",
   "Đoạn điện tâm đồ nào cần được xem xét?",
   "Cửa sổ được đánh dấu cho biết đoạn tín hiệu khó tái tạo nhất đối với mô hình.",
   "Transformer học liên kết từ bản ghi cục bộ. SVDD khoanh vùng sai số tái tạo thông thường. Vùng đánh dấu giúp định hướng xem xét tín hiệu."
  ]
 ],
 "wearable": [
  [
   "Technologies portées",
   "Comment un dispositif porté reconnaît-il les mouvements ?",
   "Le vote des classifieurs apporte 0,85 point de pourcentage sur MHEALTH et 1,62 sur USC-HAD.",
   "Les signaux sont découpés en fenêtres de cinq secondes. Plusieurs classifieurs votent pour reconnaître une activité comme la marche ou la position assise."
  ],
  [
   "Draagbare technologie",
   "Hoe herkent een draagbaar apparaat beweging?",
   "De combinatie van stemmen levert 0,85 procentpunt winst op bij MHEALTH en 1,62 bij USC-HAD.",
   "De signalen zijn in vensters van vijf seconden verdeeld. Meerdere classificatiemodellen stemmen om activiteiten zoals lopen en zitten te herkennen."
  ],
  [
   "Công nghệ đeo",
   "Thiết bị đeo nhận diện chuyển động như thế nào?",
   "Tổ hợp bỏ phiếu cải thiện 0,85 điểm phần trăm trên MHEALTH và 1,62 điểm trên USC-HAD.",
   "Tín hiệu được chia thành cửa sổ dài năm giây. Các bộ phân loại bỏ phiếu để nhận diện hoạt động như đi bộ hoặc ngồi."
  ]
 ],
 "ugent-hclm": [
  [
   "HCLM · Doctorat à Gand",
   "Le porteur a-t-il changé, le capteur ou les deux ?",
   "L’étude cherchera à savoir si une défaillance du capteur masque une évolution réelle des performances d’assemblage.",
   "Le projet doctoral de Dongxu Shen prévoit de combiner électromyographie textile, deux capteurs inertiels et données d’assemblage. Des mesures indépendantes permettront de vérifier les changements."
  ],
  [
   "HCLM · Doctoraat UGent",
   "Veranderde de drager, de sensor of allebei?",
   "Het onderzoek zal toetsen of een sensorfout een echte verandering in de montageprestaties verhult.",
   "Het doctoraat van Dongxu Shen combineert textiel-EMG, twee traagheidssensoren en montagegegevens. Onafhankelijke metingen moeten de veranderingen bevestigen."
  ],
  [
   "HCLM · Tiến sĩ tại Ghent",
   "Người đeo thay đổi, cảm biến thay đổi hay cả hai?",
   "Nghiên cứu sẽ kiểm tra liệu lỗi cảm biến có che lấp thay đổi thực trong hiệu suất lắp ráp hay không.",
   "Đề tài tiến sĩ của Dongxu Shen dự kiến kết hợp điện cơ bề mặt trên vải, hai cảm biến quán tính và dữ liệu lắp ráp. Các phép đo độc lập sẽ kiểm chứng thay đổi."
  ]
 ],
 "chatbot": [
  [
   "Psychologie des agents conversationnels",
   "Testeriez-vous encore le lecteur ?",
   "Un rappel peut modifier la décision de tester même si l’équipe conserve la même conviction.",
   "Une réparation correcte rapporte 100 points. Au départ, un test juste dans 85 % des cas apporte 25 points en espérance. Suivez l’effet de chaque réponse sur l’examen d’une autre hypothèse."
  ],
  [
   "Psychologie van chatbots",
   "Zou u de scanner nog testen?",
   "Een herinnering kan de testbeslissing veranderen, zelfs wanneer de overtuiging van het team gelijk blijft.",
   "Een juiste reparatie levert 100 punten op. Een test met 85% nauwkeurigheid voegt aanvankelijk 25 verwachte punten toe. Volg per antwoord de bereidheid om een alternatief te onderzoeken."
  ],
  [
   "Tâm lý học chatbot",
   "Bạn có tiếp tục kiểm tra máy quét không?",
   "Lời nhắc có thể làm thay đổi quyết định kiểm tra ngay cả khi niềm tin của nhóm không đổi.",
   "Sửa đúng được 100 điểm. Ban đầu phép thử có độ chính xác 85% mang thêm 25 điểm kỳ vọng. Theo dõi khả năng xem xét giả thuyết khác sau mỗi phản hồi."
  ]
 ],
 "cognitive-friction": [
  [
   "Friction cognitive",
   "Combien de temps consacrer à vérifier les conseils de l’IA ?",
   "Dans ce modèle, prolonger la vérification peut laisser trop peu de temps pour s’exercer seul.",
   "Les étudiants vérifient un programme de production. Comparez le temps de vérification au temps disponible pour s’exercer sans assistance."
  ],
  [
   "Cognitieve wrijving",
   "Hoe lang moeten studenten AI-advies controleren?",
   "In dit model kan langdurig controleren te weinig tijd overlaten om zelfstandig te oefenen.",
   "Studenten controleren een productieplanning. Vergelijk de controletijd met de tijd die overblijft om zonder hulp te oefenen."
  ],
  [
   "Ma sát nhận thức",
   "Sinh viên nên kiểm tra lời khuyên của AI trong bao lâu?",
   "Trong mô hình này, kiểm tra quá lâu có thể khiến sinh viên thiếu thời gian tự luyện tập.",
   "Sinh viên kiểm tra một lịch sản xuất. So sánh thời gian kiểm tra với phần thời gian còn lại để tự luyện tập."
  ]
 ],
 "functional-access": [
  [
   "Cognition de l’IA · Accès",
   "La machine a-t-elle mémorisé ou recalculé la réponse ?",
   "Effacer certains souvenirs permet de distinguer deux mécanismes qui donnent la même réponse.",
   "À chaque pas, la décision mémorisée disparaît avec une probabilité de 19 %, contre 10 % par marque indépendante. Comparez le rappel direct au recalcul."
  ],
  [
   "AI-cognitie · Toegang",
   "Heeft de machine het antwoord onthouden of herberekend?",
   "Door geselecteerde herinneringen te wissen kunnen we twee manieren om hetzelfde antwoord te geven onderscheiden.",
   "Per stap verdwijnt een opgeslagen beslissing met kans 19% en elk onafhankelijk teken met kans 10%. Vergelijk rechtstreeks ophalen met herberekenen."
  ],
  [
   "Nhận thức AI · Truy cập",
   "Máy nhớ hay tính lại câu trả lời?",
   "Xóa có chọn lọc một phần bộ nhớ giúp phân biệt hai cơ chế tạo ra cùng câu trả lời.",
   "Mỗi bước, xác suất xóa quyết định đã lưu là 19%, còn xác suất xóa từng dấu độc lập là 10%. So sánh truy xuất trực tiếp với tính lại."
  ]
 ],
 "ba-decision": [
  [
   "Gestion · Tarification",
   "Comment un stock limité modifie-t-il le prix ?",
   "Avec 800 unités à vendre, le prix le plus rentable de la grille passe de 86 € à 92 €.",
   "La demande de départ est de 1 000 unités à 80 € et l’élasticité vaut −1,8. Pour chaque prix, les ventes sont limitées par le stock et par la demande."
  ],
  [
   "Bedrijfsanalyse · Prijszetting",
   "Hoe beïnvloedt een beperkte voorraad de prijs?",
   "Bij een voorraad van 800 stuks stijgt de winstgevendste prijs op het rooster van € 86 naar € 92.",
   "De uitgangsvraag is 1.000 stuks bij € 80 en de elasticiteit is −1,8. Bij elke prijs wordt de verkoop begrensd door zowel voorraad als vraag."
  ],
  [
   "Kinh doanh · Định giá",
   "Tồn kho giới hạn ảnh hưởng thế nào đến định giá?",
   "Khi chỉ có 800 sản phẩm để bán, mức giá sinh lợi nhất trong các giá thử tăng từ 86 € lên 92 €.",
   "Nhu cầu cơ sở là 1.000 sản phẩm ở giá 80 €, độ co giãn bằng −1,8. Với từng giá, doanh số bị giới hạn bởi cả lượng hàng và nhu cầu."
  ]
 ],
 "ai-forecast": [
  [
   "IA · Prévision de la demande",
   "Quelle prévision gagne en cas de rupture de stock ?",
   "La prévision saisonnière est plus proche des ventes. Le boosting de gradient est plus proche de la demande.",
   "Le magasin parisien a vendu ses 55 pulls noirs. Dans la simulation, 92 demandes permettent de comparer prévision des ventes et prévision de la demande réelle."
  ],
  [
   "AI · Vraagprognoses",
   "Welke voorspelling wint als de voorraad op is?",
   "De seizoensprognose benadert de verkoop beter. Gradient boosting benadert de vraag beter.",
   "De Parijse winkel verkocht alle 55 zwarte truien. Met de 92 aanvragen in de simulatie kunnen we verkoopprognoses en vraagprognoses vergelijken."
  ],
  [
   "AI · Dự báo nhu cầu",
   "Dự báo nào tốt hơn khi hết hàng?",
   "Dự báo mùa vụ sát doanh số hơn. Mô hình tăng cường gradient sát nhu cầu hơn.",
   "Cửa hàng Paris bán hết 55 áo len đen. Trong mô phỏng, 92 yêu cầu mua cho phép đối chiếu dự báo doanh số với dự báo nhu cầu thực."
  ]
 ],
 "ai-innovation": [
  [
   "IA · Calendrier d’investissement",
   "Quand l’usine doit-elle investir ?",
   "Pour une même prévision de l’IA, une équipe investit au quatrième trimestre et l’autre attend.",
   "L’usine ne pourrait pas récupérer la moitié du coût de la ligne. Comparez les décisions lorsque l’incertitude sur la demande est fixée à 60 %."
  ],
  [
   "AI · Investeringsmoment",
   "Wanneer moet de fabriek investeren?",
   "Bij dezelfde AI-prognose investeert één team in het vierde kwartaal en wacht het andere af.",
   "De fabriek kan de helft van de investering in de lijn niet terugverdienen bij verkoop. Vergelijk beslissingen bij 60% vraagonzekerheid."
  ],
  [
   "AI · Thời điểm đầu tư",
   "Nhà máy nên đầu tư khi nào?",
   "Với cùng dự báo AI, một nhóm đầu tư vào quý IV, nhóm còn lại tiếp tục chờ.",
   "Nhà máy không thể thu hồi một nửa chi phí dây chuyền. So sánh quyết định khi đặt mức bất định về nhu cầu là 60%."
  ]
 ],
 "ai-strategy": [
  [
   "Stratégie IA · Délégation",
   "La rédaction par IA vaut-elle son prix ?",
   "Quand le personnel progresse, même le service le plus rapide peut perdre son avantage une fois les frais déduits.",
   "Au départ, rapidité et rigueur ont le même poids. À chaque tour, le poids de la rapidité comble 20 % de l’écart qui le sépare de la cible de 85 %."
  ],
  [
   "AI-strategie · Delegatie",
   "Loont het om AI te laten schrijven?",
   "Naarmate medewerkers beter worden, kan zelfs de snelste dienst na aftrek van de kosten zijn voordeel verliezen.",
   "Snelheid en zorgvuldigheid wegen eerst even zwaar. Elke ronde wordt 20% van de afstand tussen het gewicht van snelheid en het doel van 85% overbrugd."
  ],
  [
   "Chiến lược AI · Ủy quyền",
   "Có đáng trả phí để AI soạn thảo?",
   "Khi kỹ năng nhân viên tăng, ngay cả dịch vụ nhanh nhất cũng có thể mất lợi thế sau khi trừ phí.",
   "Ban đầu tốc độ và sự kỹ lưỡng có trọng số như nhau. Mỗi vòng, trọng số tốc độ thu hẹp 20% khoảng cách tới mục tiêu 85%."
  ]
 ],
 "creative-output": [
  [
   "Créativité",
   "Les retours de l’IA ont-ils rendu les idées plus originales ?",
   "Les groupes seraient à égalité si environ 37,9 % des idées non évaluées atteignaient le seuil d’originalité.",
   "Les juges utilisent un seuil fixe. Sur 42 idées évaluées, 70 % donnent 29,4 idées admissibles en espérance. Faites varier le taux de réussite des 28 autres."
  ],
  [
   "Creatieve productie",
   "Leidde AI-feedback tot originelere ideeën?",
   "De groepen zouden gelijk eindigen als ongeveer 37,9% van de onbeoordeelde ideeën aan de originaliteitseis voldeed.",
   "De beoordelaars hanteren een vaste norm. Van 42 beoordeelde ideeën voldoen er bij 70% naar verwachting 29,4. Varieer het aandeel van de 28 overige ideeën dat voldoet."
  ],
  [
   "Sáng tạo",
   "Phản hồi của AI có giúp ý tưởng độc đáo hơn?",
   "Hai nhóm sẽ hòa nếu khoảng 37,9% ý tưởng chưa chấm đáp ứng tiêu chí độc đáo.",
   "Giám khảo dùng ngưỡng cố định. Với 42 ý tưởng đã chấm, tỷ lệ 70% cho 29,4 ý tưởng đạt chuẩn theo kỳ vọng. Hãy thay đổi tỷ lệ đạt của 28 ý tưởng còn lại."
  ]
 ],
 "ai-marketing": [
  [
   "IA et marketing",
   "La publicité la mieux notée obtient-elle le plus de voix ?",
   "La publicité personnalisée obtient une meilleure moyenne, mais seuls 40 % des spectateurs la préfèrent.",
   "L’écart moyen initial est de 0,40 point. L’effet de l’ordre de présentation partage les 20 % de personnes initialement neutres entre les deux publicités."
  ],
  [
   "AI in marketing",
   "Krijgt de hoogst beoordeelde advertentie de meeste stemmen?",
   "De gepersonaliseerde advertentie scoort gemiddeld hoger, maar slechts 40% van de kijkers geeft er de voorkeur aan.",
   "Het aanvankelijke gemiddelde verschil is 0,40 punt. Door de volgorde van vertoning verdeelt de aanvankelijk neutrale 20% zich gelijk over de advertenties."
  ],
  [
   "AI trong tiếp thị",
   "Quảng cáo có điểm cao hơn có giành được nhiều phiếu hơn không?",
   "Quảng cáo cá nhân hóa đạt điểm trung bình cao hơn nhưng chỉ 40% người xem thích hơn.",
   "Chênh lệch điểm trung bình ban đầu là 0,40. Hiệu ứng thứ tự trình chiếu chia đều 20% người xem ban đầu trung lập cho hai quảng cáo."
  ]
 ],
 "critical-infrastructure": [
  [
   "Infrastructures critiques",
   "L’opérateur peut-il accepter la demande de refroidissement ?",
   "Une mesure périmée ou une autorisation révoquée peut bloquer la demande d’un modèle approuvé.",
   "La consigne de 5 °C diffère de la température estimée. La simulation tient compte d’une erreur de mesure de 0,20 °C, du réchauffement possible et d’un délai de deux secondes."
  ],
  [
   "Kritieke infrastructuur",
   "Mag de operator het koelverzoek aanvaarden?",
   "Een verouderde meting of ingetrokken toestemming kan een verzoek van een goedgekeurd model blokkeren.",
   "De ingestelde 5 °C verschilt van de geschatte temperatuur. De simulatie houdt rekening met 0,20 °C meetfout, mogelijke opwarming en twee seconden vertraging."
  ],
  [
   "Hạ tầng trọng yếu",
   "Người vận hành có thể chấp nhận yêu cầu làm mát không?",
   "Số đo quá cũ hoặc quyền đã thu hồi có thể chặn yêu cầu của một mô hình đã được phê duyệt.",
   "Mức đặt 5 °C khác nhiệt độ ước tính. Mô phỏng xét sai số đo 0,20 °C, khả năng tăng nhiệt và độ trễ hai giây."
  ]
 ],
 "enterprise-security": [
  [
   "Paiements ERP · Démo",
   "Quels paiements faut-il réexaminer ?",
   "Deux échanges simultanés améliorent la liste de contrôle. Aucun échange isolé ne réussit le même test.",
   "Sur 48 paiements simulés, huit contrôles humains restent disponibles après les vérifications obligatoires. Comparez les bornes inférieures pour un échange et pour deux échanges."
  ],
  [
   "ERP-betalingen · Demo",
   "Welke betalingen verdienen een tweede controle?",
   "Twee wissels samen verbeteren de controlelijst. Geen enkele afzonderlijke wissel doorstaat dezelfde toets.",
   "Na de verplichte controles zijn er acht extra menselijke controles voor 48 gesimuleerde betalingen. Vergelijk de ondergrenzen bij één en twee wissels."
  ],
  [
   "Thanh toán ERP · Mô phỏng",
   "Khoản thanh toán nào cần xem xét lại?",
   "Hai hoán đổi kết hợp giúp cải thiện danh sách rà soát. Không hoán đổi riêng lẻ nào vượt qua cùng phép kiểm tra.",
   "Sau bước bắt buộc, nhóm còn tám lượt rà soát thủ công cho 48 thanh toán mô phỏng. So sánh cận dưới khi đổi một cặp và hai cặp."
  ]
 ],
 "ai-rollout": [
  [
   "Pilote IA · Valeur économique",
   "L’entreprise doit-elle étendre son projet pilote d’IA ?",
   "Une seule commande non autorisée suspendrait l’extension malgré 720 € d’économies mensuelles.",
   "Pour 1 000 commandes, chaque minute économisée vaut 0,60 €. Au taux d’exception de 12 %, traiter les exceptions mobilise 1 800 minutes. Déduisez ensuite le coût des contrôles."
  ],
  [
   "AI-proefproject · Bedrijfswaarde",
   "Moet het bedrijf zijn AI-proefproject uitbreiden?",
   "Eén ongeoorloofde bestelling zou de uitbreiding stilleggen, ondanks een maandelijkse besparing van € 720.",
   "Bij 1.000 bestellingen is elke bespaarde minuut € 0,60 waard. Bij 12% uitzonderingen kost de afhandeling ervan 1.800 minuten. Trek ook de controlekosten af."
  ],
  [
   "Thí điểm AI · Giá trị kinh doanh",
   "Doanh nghiệp có nên mở rộng thí điểm AI?",
   "Chỉ một đơn hàng chưa được phép cũng sẽ chặn việc mở rộng dù tiết kiệm 720 € mỗi tháng.",
   "Với 1.000 đơn, một phút tiết kiệm trị giá 0,60 €. Nếu tỷ lệ ngoại lệ là 12%, nhân viên cần 1.800 phút xử lý ngoại lệ. Sau đó trừ chi phí kiểm soát."
  ]
 ],
 "cyber-recovery": [
  [
   "Reprise après incident",
   "Quelles commandes peuvent reprendre après un incident ?",
   "L’entrepôt peut débloquer 76 commandes et en suspendre 20. Quatre étaient déjà exécutées.",
   "Pour ce poste simulé, chaque demande coûte 1 € à vérifier et chacun des huit reçus coûte 6 € à rapprocher. Une commande non servie coûte 30 €."
  ],
  [
   "Herstel na een cyberincident",
   "Welke bestellingen kunnen na een incident worden hervat?",
   "Het magazijn kan 76 bestellingen vrijgeven en moet er 20 tegenhouden. Vier waren al uitgevoerd.",
   "In deze gesimuleerde dienst kost controle € 1 per verzoek en afstemming € 6 per ontvangstbewijs voor acht bewijzen. Elke niet-uitgevoerde bestelling kost € 30."
  ],
  [
   "Khôi phục sau sự cố mạng",
   "Sau sự cố, có thể tiếp tục xử lý những đơn hàng nào?",
   "Kho có thể giải phóng 76 đơn và tạm giữ 20 đơn. Bốn đơn đã hoàn tất từ trước.",
   "Trong ca mô phỏng, kiểm tra mỗi yêu cầu tốn 1 €, đối soát mỗi chứng từ trong tám chứng từ tốn 6 €. Mỗi đơn không phục vụ được gây chi phí 30 €."
  ]
 ]
};
  const choices = ['en','fr','nl','vi'];
  const picker = document.getElementById('gallery-lang');
  const requested = new URLSearchParams(location.search).get('lang');
  let locale = choices.includes(requested) ? requested : 'en';
  const byId = id => document.getElementById(id);
  const t = text => locale === 'en' ? text : dictionary[text]?.[choices.indexOf(locale)-1] ?? text;
  const entries = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode;
    const source = node.data;
    const key = source.trim();
    if (node.parentElement.closest('script,style,noscript,#question,#message,#description,#credit,#lab,#source,#count,#choice,#gallery-lang')) continue;
    if (Object.hasOwn(dictionary,key)) entries.push(() => {node.data = source.replace(key,t(key));});
  }
  for (const attr of ['aria-label','title','content']) {
    for (const node of document.querySelectorAll('['+attr+']')) {
      const key = node.getAttribute(attr);
      if (Object.hasOwn(dictionary,key)) entries.push(()=>node.setAttribute(attr,t(key)));
    }
  }
  function link(anchor) {
    if (!anchor.hasAttribute('href') || anchor.hasAttribute('download')) return;
    const url = new URL(anchor.href);
    const same = url.protocol===location.protocol && url.host===location.host;
    if (!same && url.hostname!=='kimphuctran.github.io') return;
    if (!url.pathname.endsWith('/') && !url.pathname.endsWith('.html')) return;
    url.searchParams.set('lang',locale);
    anchor.href = url.href;
  }
  const originalTitle = document.title;
  const interactive = !!byId('choice');
  const list = [];
  const label = () => t('Original explanation in English');
  function originalNote(parent) {
    const box=document.createElement('details');
    box.className='original-note';
    box.append(document.createElement('summary'),document.createElement('p'));
    box.lastChild.lang='en';
    parent.append(box);
    return box;
  }
  function fillNote(box,content) {
    box.hidden=locale==='en';
    box.firstChild.textContent=label();
    box.lastChild.textContent=content;
    box.open=false;
  }
  function activeData(id) { return cards[id]?.[choices.indexOf(locale)-1]; }
  if (!interactive) {
    for (const section of document.querySelectorAll('section[id]')) {
      const img=section.querySelector('img');
      if(!img)continue;
      const alt=img.alt, heading=section.getAttribute('aria-label');
      const h=document.createElement('h3');
      section.prepend(h);
      const paragraph=section.querySelector('details p');
      const detail=paragraph && paragraph.textContent;
      const more=paragraph && originalNote(paragraph.parentElement);
      const caption=document.createElement('p');
      caption.className='translated-caption';
      img.parentElement.after(caption);
      list.push(()=>{
        const data=activeData(section.id);
        img.alt=data ? data[1]+' '+data[2]+' '+data[3] : t(alt);
        section.setAttribute('aria-label',data ? data[1] : t(heading));
        h.hidden=locale==='en';
        caption.hidden=locale==='en'||!data;
        h.textContent=data ? data[1] : t(alt);
        caption.textContent=data ? data[2] : t(heading);
        if(paragraph){
          paragraph.textContent=data ? data[3] : detail;
          fillNote(more,detail);
        }
      });
    }
  }
  const more=interactive && originalNote(byId('more'));
  const overviewKeys = interactive ? ['question','message','description','credit','source'].map(id=>[id,byId(id)]) : [];
  function current() {
    if(!interactive)return;
    const data=activeData(byId('choice').value);
    if(idx<0) {
      for(const [,element] of overviewKeys)element.textContent=t(element.textContent);
      byId('count').textContent=t('Three research areas');
      document.title=t('Research overview · Kim Phuc Tran');
      more.hidden=true;
    } else {
      const f=figures[idx];
      if(data) {
        byId('question').textContent=data[1];
        byId('message').textContent=data[2];
        byId('view').setAttribute('aria-label', data[2]+' '+data[3]);
        byId('description').textContent=data[3];
        byId('count').textContent=t('Figure')+' '+figureNumber(idx)+' / '+figures.length;
        byId('source').textContent=t(byId('source').textContent);
        byId('lab').textContent=t('Open lab');
        document.title=data[0]+' · Kim Phuc Tran';
      }
      fillNote(more,f.details);
    }
    link(byId('open'));
    link(byId('lab'));
  }
  function apply() {
    picker.value=locale;
    document.documentElement.lang=locale;
    picker.setAttribute('aria-label',t('Language'));
    entries.forEach(f=>f());
    list.forEach(f=>f());
    if (interactive) {
      const expanded=byId('more').open;
      for(const option of byId('choice').options) {
        const i=figures.findIndex(f=>f.id===option.value);
        option.textContent=i<0?t('Research overview'):optionLabel(i,activeData(option.value)?.[0]??titles[i]);
      }
      document.querySelectorAll('#choice optgroup').forEach((el,i)=>{el.label=t(areas[i].title);});
      show(idx,false);
      byId('more').open=expanded;
      const frame=byId('erpFrame');
      if (frame.hasAttribute('src')) frame.removeAttribute('src');
    } else document.title=t(originalTitle);
    for(const a of document.querySelectorAll('a[href]'))link(a);
  }
  window.refreshGalleryText=current;
  picker.addEventListener('change',()=>{
    locale=picker.value;
    const url=new URL(location.href);
    url.searchParams.set('lang',locale);
    try { history.replaceState(history.state,'',url.href); } catch { /* Local copy */ }
    apply();
  });
  apply();
})();
