import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, engine
from app import models, crud, schemas

models.Base.metadata.create_all(bind=engine)


def _graduate(ship, months_ago: int):
    ship.status = "graduated"
    ship.end_date = datetime.utcnow() - timedelta(days=30 * months_ago)


def seed():
    db = SessionLocal()
    try:
        existing = crud.get_craft(db, craft_id=1)
        if existing:
            print("数据库已有数据，跳过种子数据初始化")
            return

        craft_juci = crud.create_craft(
            db,
            schemas.CraftCreate(
                name="锔瓷",
                code="JUCI",
                origin_intro="锔瓷是中国古代一种修复破碎瓷器的传统技艺，始于宋代，盛于明清。民间有\"没有金刚钻，别揽瓷器活\"之说，锔匠用金钢钻在碎瓷片上钻孔，再用铜、铁或银制的锔钉嵌入孔中，将碎片牢牢拼接，使破瓷重圆。此技艺既讲究严丝合缝的实用修复，又追求巧夺天工的审美意趣，许多传世珍品皆赖此技得以流传。",
            ),
        )
        print(f"已创建技艺: {craft_juci.name}")

        crud.create_stage(
            db,
            schemas.StageCreate(
                name="入门",
                order_index=1,
                description="掌握锔瓷的基本工具使用与修复理念",
                required_works=2,
                requirements=[
                    schemas.StageRequirementCreate(
                        subject_name="认识锔瓷工具",
                        description="金钢钻、锔钉、锤子、钳子等工具的识别与用途",
                    ),
                    schemas.StageRequirementCreate(
                        subject_name="瓷片拼接定位",
                        description="将碎瓷片对缝定位，用绳带捆扎固定",
                    ),
                ],
            ),
            craft_id=craft_juci.id,
        )
        crud.create_stage(
            db,
            schemas.StageCreate(
                name="学徒",
                order_index=2,
                description="熟练钻孔与锔钉嵌入，完成完整器物修复",
                required_works=5,
                requirements=[
                    schemas.StageRequirementCreate(
                        subject_name="金钢钻钻孔",
                        description="沿裂纹两侧精准钻孔，孔位对称，深浅适宜",
                    ),
                    schemas.StageRequirementCreate(
                        subject_name="锔钉制作与嵌入",
                        description="根据器物材质制作合适锔钉，锤击嵌入使碎片紧密咬合",
                    ),
                    schemas.StageRequirementCreate(
                        subject_name="补缝打磨",
                        description="用油灰填补缝隙，打磨光滑，保持器物原貌",
                    ),
                ],
            ),
            craft_id=craft_juci.id,
        )
        crud.create_stage(
            db,
            schemas.StageCreate(
                name="出师",
                order_index=3,
                description="独立完成复杂器物修复，并形成个人风格",
                required_works=3,
                requirements=[
                    schemas.StageRequirementCreate(
                        subject_name="复杂器物修复",
                        description="修复多碎片、贵重金属或有文物价值的器物",
                    ),
                    schemas.StageRequirementCreate(
                        subject_name="锔钉艺术化设计",
                        description="将锔钉排列成图案或纹饰，修复与审美并重",
                    ),
                ],
            ),
            craft_id=craft_juci.id,
        )
        print(f"已为{craft_juci.name}创建3个阶段")

        craft_jinshan = crud.create_craft(
            db,
            schemas.CraftCreate(
                name="金缮",
                code="JINSHAN",
                origin_intro="金缮，又称漆缮，源于中国髹漆工艺，后传至日本并在当地发扬光大。此法以天然大漆粘合破碎器物，再在漆缝之上敷以金粉或金箔，使残缺之处化为金色的纹饰。金缮讲究\"物哀\"之美，直面残缺而不遮掩，以金饰之，赋予破损器物新的生命与美学价值，故有\"残缺即是美\"之谓。",
            ),
        )
        print(f"已创建技艺: {craft_jinshan.name}")

        crud.create_stage(
            db,
            schemas.StageCreate(
                name="入门",
                order_index=1,
                description="熟悉天然大漆特性与基础髹漆工艺",
                required_works=2,
                requirements=[
                    schemas.StageRequirementCreate(
                        subject_name="大漆材料认知",
                        description="生漆、熟漆、推光漆的区别与适用场景",
                    ),
                    schemas.StageRequirementCreate(
                        subject_name="碎瓷拼对清理",
                        description="清理断面残污，将碎片对合定位",
                    ),
                ],
            ),
            craft_id=craft_jinshan.id,
        )
        crud.create_stage(
            db,
            schemas.StageCreate(
                name="学徒",
                order_index=2,
                description="掌握漆艺粘合与金粉敷饰的完整工序",
                required_works=4,
                requirements=[
                    schemas.StageRequirementCreate(
                        subject_name="漆层粘合",
                        description="用生漆调麦粉或糯米糊粘合碎片，阴干固化",
                    ),
                    schemas.StageRequirementCreate(
                        subject_name="漆灰补缺",
                        description="以漆灰填补缺失部位，反复髹涂打磨",
                    ),
                    schemas.StageRequirementCreate(
                        subject_name="金粉敷饰",
                        description="在漆面之上敷贴金粉或金箔，罩漆推光",
                    ),
                ],
            ),
            craft_id=craft_jinshan.id,
        )
        crud.create_stage(
            db,
            schemas.StageCreate(
                name="出师",
                order_index=3,
                description="独立完成大型复杂文物的金缮修复",
                required_works=3,
                requirements=[
                    schemas.StageRequirementCreate(
                        subject_name="文物级修复",
                        description="对有历史价值的器物进行可逆性金缮修复",
                    ),
                    schemas.StageRequirementCreate(
                        subject_name="艺术化金线设计",
                        description="利用金线形成独特构图，残缺化为装饰亮点",
                    ),
                ],
            ),
            craft_id=craft_jinshan.id,
        )
        print(f"已为{craft_jinshan.name}创建3个阶段")

        craft_guji = crud.create_craft(
            db,
            schemas.CraftCreate(
                name="古籍修复",
                code="GUJI",
                origin_intro="古籍修复是中国传统文献保护技艺，始于唐代，兴盛于明清，有\"书郎中\"、\"补书匠\"之谓。修复师以纸张、浆糊、针线为媒，对虫蛀、水浸、散页、脱线的古籍进行脱酸、补缀、托裱、装订，使残破损毁的典籍重获新生。此技艺需通晓历代纸张、版刻、装帧形制，被誉为\"续命丹青之手\"。",
            ),
        )
        print(f"已创建技艺: {craft_guji.name}（濒危技艺样例）")

        crud.create_stage(
            db,
            schemas.StageCreate(
                name="入门",
                order_index=1,
                description="认识古籍版本、纸张与基本修补工具",
                required_works=2,
                requirements=[
                    schemas.StageRequirementCreate(
                        subject_name="纸张识别",
                        description="麻纸、皮纸、竹纸等历代纸张的识别与选配",
                    ),
                    schemas.StageRequirementCreate(
                        subject_name="浆糊制作",
                        description="天然小麦淀粉浆糊的熬制与使用",
                    ),
                ],
            ),
            craft_id=craft_guji.id,
        )
        crud.create_stage(
            db,
            schemas.StageCreate(
                name="学徒",
                order_index=2,
                description="掌握补洞、溜口、接脑等基础修补技法",
                required_works=4,
                requirements=[
                    schemas.StageRequirementCreate(
                        subject_name="虫蛀补洞",
                        description="以相近古纸用浆糊修补虫蛀孔洞",
                    ),
                    schemas.StageRequirementCreate(
                        subject_name="托裱复背",
                        description="在书叶背面托以新纸，加固纸基",
                    ),
                ],
            ),
            craft_id=craft_guji.id,
        )
        crud.create_stage(
            db,
            schemas.StageCreate(
                name="出师",
                order_index=3,
                description="独立完成善本、珍本的整套修复流程",
                required_works=3,
                requirements=[
                    schemas.StageRequirementCreate(
                        subject_name="线装重装",
                        description="四眼线装、六眼线装、金镶玉装等装帧形制",
                    ),
                    schemas.StageRequirementCreate(
                        subject_name="文献脱酸",
                        description="对酸化纸张进行碱化脱酸处理",
                    ),
                ],
            ),
            craft_id=craft_guji.id,
        )
        print(f"已为{craft_guji.name}创建3个阶段")

        juci_gen1 = crud.create_artisan(
            db,
            schemas.ArtisanCreate(
                name="陈敬之",
                title="锔瓷宗师",
                craft_id=craft_juci.id,
                biography="清末民初锔瓷大家，北京\"锔瓷陈\"一脉的创始人。以修复宫廷御用瓷器闻名于世，所锔器物滴水不漏，锔钉排列如星图，时人谓之\"神手\"。",
                is_representative=True,
                generation=1,
            ),
        )
        print(f"已创建传承人: {juci_gen1.name} (第{juci_gen1.generation}代)")

        juci_gen2a = crud.create_artisan(
            db,
            schemas.ArtisanCreate(
                name="陈守仁",
                title="锔瓷大师",
                craft_id=craft_juci.id,
                biography="陈敬之长子，自幼随父学艺，尽得真传。创立\"梅花锔\"钉法，将锔钉排列为梅花图案，修复兼具装饰之美。",
                is_representative=True,
                generation=2,
            ),
        )
        juci_gen2b = crud.create_artisan(
            db,
            schemas.ArtisanCreate(
                name="王德福",
                title="锔瓷师",
                craft_id=craft_juci.id,
                biography="陈敬之外姓弟子，擅长修复民间日用瓷，走街串巷数十年，人称\"锔王\"。",
                generation=2,
            ),
        )
        print(f"已创建传承人: {juci_gen2a.name}, {juci_gen2b.name} (第2代)")

        juci_gen3a = crud.create_artisan(
            db,
            schemas.ArtisanCreate(
                name="陈锡良",
                title="锔瓷大师",
                craft_id=craft_juci.id,
                biography="陈守仁之子，国家级非物质文化遗产锔瓷技艺代表性传承人。致力于锔瓷技艺的抢救与传播，著有《锔瓷图谱》。",
                is_representative=True,
                generation=3,
            ),
        )
        juci_gen3b = crud.create_artisan(
            db,
            schemas.ArtisanCreate(
                name="李巧云",
                title="锔瓷师",
                craft_id=craft_juci.id,
                biography="王德福之女，继承父业，以修复古旧茶器见长，作品细腻雅致。",
                generation=3,
            ),
        )
        juci_gen3c = crud.create_artisan(
            db,
            schemas.ArtisanCreate(
                name="张木匠",
                title="在传徒弟",
                craft_id=craft_juci.id,
                biography="陈守仁晚年所收关门弟子，正在学徒阶段，专攻文房瓷器修复。",
                generation=3,
            ),
        )
        print(f"已创建传承人: {juci_gen3a.name}, {juci_gen3b.name}, {juci_gen3c.name} (第3代)")

        juci_gen4a = crud.create_artisan(
            db,
            schemas.ArtisanCreate(
                name="陈念祖",
                title="青年锔瓷师",
                craft_id=craft_juci.id,
                biography="陈锡良之子，家学渊源，尝试将现代设计理念融入传统锔瓷。",
                generation=4,
            ),
        )
        juci_gen4b = crud.create_artisan(
            db,
            schemas.ArtisanCreate(
                name="赵青瓷",
                title="入门弟子",
                craft_id=craft_juci.id,
                biography="陈锡良新收弟子，刚入师门，尚在入门阶段学习。",
                generation=4,
            ),
        )
        print(f"已创建传承人: {juci_gen4a.name}, {juci_gen4b.name} (第4代)")

        ship1 = crud.create_apprenticeship(
            db,
            schemas.ApprenticeshipCreate(
                master_id=juci_gen1.id,
                apprentice_id=juci_gen2a.id,
                craft_id=craft_juci.id,
            ),
        )
        _graduate(ship1, 56)
        db.commit()
        ship2 = crud.create_apprenticeship(
            db,
            schemas.ApprenticeshipCreate(
                master_id=juci_gen1.id,
                apprentice_id=juci_gen2b.id,
                craft_id=craft_juci.id,
            ),
        )
        _graduate(ship2, 50)
        db.commit()
        ship3 = crud.create_apprenticeship(
            db,
            schemas.ApprenticeshipCreate(
                master_id=juci_gen2a.id,
                apprentice_id=juci_gen3a.id,
                craft_id=craft_juci.id,
            ),
        )
        _graduate(ship3, 28)
        db.commit()
        ship4 = crud.create_apprenticeship(
            db,
            schemas.ApprenticeshipCreate(
                master_id=juci_gen2b.id,
                apprentice_id=juci_gen3b.id,
                craft_id=craft_juci.id,
            ),
        )
        _graduate(ship4, 20)
        db.commit()
        ship5 = crud.create_apprenticeship(
            db,
            schemas.ApprenticeshipCreate(
                master_id=juci_gen2a.id,
                apprentice_id=juci_gen3c.id,
                craft_id=craft_juci.id,
            ),
        )
        ship6 = crud.create_apprenticeship(
            db,
            schemas.ApprenticeshipCreate(
                master_id=juci_gen3a.id,
                apprentice_id=juci_gen4a.id,
                craft_id=craft_juci.id,
            ),
        )
        _graduate(ship6, 8)
        db.commit()
        ship7 = crud.create_apprenticeship(
            db,
            schemas.ApprenticeshipCreate(
                master_id=juci_gen3a.id,
                apprentice_id=juci_gen4b.id,
                craft_id=craft_juci.id,
            ),
        )
        print(f"已创建锔瓷谱系 {7} 条师徒关系（近5年出师：ship1~4+6，共5人）")

        js_gen1 = crud.create_artisan(
            db,
            schemas.ArtisanCreate(
                name="林清源",
                title="金缮宗师",
                craft_id=craft_jinshan.id,
                biography="清代漆艺名家，福建福州人。以金缮修复名震东南，所修器物金纹流畅，光泽温润，被誉为\"林一金\"。",
                is_representative=True,
                generation=1,
            ),
        )
        print(f"已创建传承人: {js_gen1.name} (第{js_gen1.generation}代)")

        js_gen2a = crud.create_artisan(
            db,
            schemas.ArtisanCreate(
                name="林继昌",
                title="金缮大师",
                craft_id=craft_jinshan.id,
                biography="林清源之子，继承父业并远赴日本交流漆艺，融合中日技法，创\"流云金\"纹法。",
                is_representative=True,
                generation=2,
            ),
        )
        js_gen2b = crud.create_artisan(
            db,
            schemas.ArtisanCreate(
                name="郑慧娘",
                title="金缮师",
                craft_id=craft_jinshan.id,
                biography="林清源唯一女弟子，以细腻温婉的金线风格独树一帜，尤擅修复茶具与文房小件。",
                generation=2,
            ),
        )
        print(f"已创建传承人: {js_gen2a.name}, {js_gen2b.name} (第2代)")

        js_gen3a = crud.create_artisan(
            db,
            schemas.ArtisanCreate(
                name="林墨白",
                title="金缮大师",
                craft_id=craft_jinshan.id,
                biography="林继昌之子，省级非物质文化遗产金缮技艺代表性传承人。创办\"漆缘堂\"金缮工作室，授徒传艺。",
                is_representative=True,
                generation=3,
            ),
        )
        js_gen3b = crud.create_artisan(
            db,
            schemas.ArtisanCreate(
                name="周蕴玉",
                title="金缮师",
                craft_id=craft_jinshan.id,
                biography="郑慧娘之徒，专攻古陶瓷金缮修复，曾参与多件博物馆藏文物修复工作。",
                generation=3,
            ),
        )
        print(f"已创建传承人: {js_gen3a.name}, {js_gen3b.name} (第3代)")

        js_gen4a = crud.create_artisan(
            db,
            schemas.ArtisanCreate(
                name="苏浣砂",
                title="在传徒弟",
                craft_id=craft_jinshan.id,
                biography="林墨白弟子，在学徒阶段，主攻茶器金缮修复。",
                generation=4,
            ),
        )
        print(f"已创建传承人: {js_gen4a.name} (第4代)")

        s_ship1 = crud.create_apprenticeship(
            db,
            schemas.ApprenticeshipCreate(
                master_id=js_gen1.id,
                apprentice_id=js_gen2a.id,
                craft_id=craft_jinshan.id,
            ),
        )
        _graduate(s_ship1, 58)
        db.commit()
        s_ship2 = crud.create_apprenticeship(
            db,
            schemas.ApprenticeshipCreate(
                master_id=js_gen1.id,
                apprentice_id=js_gen2b.id,
                craft_id=craft_jinshan.id,
            ),
        )
        _graduate(s_ship2, 52)
        db.commit()
        s_ship3 = crud.create_apprenticeship(
            db,
            schemas.ApprenticeshipCreate(
                master_id=js_gen2a.id,
                apprentice_id=js_gen3a.id,
                craft_id=craft_jinshan.id,
            ),
        )
        _graduate(s_ship3, 32)
        db.commit()
        s_ship4 = crud.create_apprenticeship(
            db,
            schemas.ApprenticeshipCreate(
                master_id=js_gen2b.id,
                apprentice_id=js_gen3b.id,
                craft_id=craft_jinshan.id,
            ),
        )
        _graduate(s_ship4, 22)
        db.commit()
        s_ship5 = crud.create_apprenticeship(
            db,
            schemas.ApprenticeshipCreate(
                master_id=js_gen3a.id,
                apprentice_id=js_gen4a.id,
                craft_id=craft_jinshan.id,
            ),
        )
        print(f"已创建金缮谱系 {5} 条师徒关系（近5年出师：s_ship1~4，共4人）")

        guji_gen1 = crud.create_artisan(
            db,
            schemas.ArtisanCreate(
                name="韦瀚章",
                title="古籍修复师",
                craft_id=craft_guji.id,
                biography="原国家图书馆古籍修复组老技师，现年八十七岁，从事古籍修复六十余年。曾主持《永乐大典》残卷、敦煌写经等多项国宝级修复工程。因年事已高，近年无力收徒，所会技艺恐成绝响。",
                is_representative=True,
                generation=1,
            ),
        )
        print(f"已创建濒危技艺传承人: {guji_gen1.name}（仅存1人，无徒弟）")

        work1 = crud.create_work(
            db,
            schemas.WorkCreate(
                artisan_id=juci_gen3a.id,
                craft_id=craft_juci.id,
                stage_id=crud.get_stages_by_craft(db, craft_juci.id)[2].id,
                title="梅花锔青花缠枝莲纹罐",
                description="清代青花罐，腹部裂为三片，采用祖传梅花锔法，以铜质锔钉排列为五瓣梅花三朵，既修复又装饰。",
            ),
        )
        crud.create_work_assessment(
            db,
            schemas.WorkAssessmentCreate(
                work_id=work1.id,
                assessor_id=juci_gen2a.id,
                grade="甲上品",
                score=95,
                comment="锔钉排布严整，梅花造型栩栩如生，修复痕迹化而为美，深得家传之妙。",
            ),
        )

        work2 = crud.create_work(
            db,
            schemas.WorkCreate(
                artisan_id=juci_gen3b.id,
                craft_id=craft_juci.id,
                stage_id=crud.get_stages_by_craft(db, craft_juci.id)[2].id,
                title="银钉锔宋代建盏",
                description="宋代兔毫建盏，口沿磕损并有一纵向裂纹，以纯银锔钉三枚固定，严丝合缝，包浆浑厚。",
            ),
        )
        crud.create_work_assessment(
            db,
            schemas.WorkAssessmentCreate(
                work_id=work2.id,
                assessor_id=juci_gen2b.id,
                grade="甲中品",
                score=88,
                comment="银钉与建盏气质相合，钻孔精准，锤功扎实。",
            ),
        )

        work3 = crud.create_work(
            db,
            schemas.WorkCreate(
                artisan_id=js_gen3a.id,
                craft_id=craft_jinshan.id,
                stage_id=crud.get_stages_by_craft(db, craft_jinshan.id)[2].id,
                title="流云金缮青瓷龙耳瓶",
                description="南宋龙泉青瓷瓶，颈部断裂，以金缮修复，金线化为流云纹环绕瓶颈，残缺处反成点睛之笔。",
            ),
        )
        crud.create_work_assessment(
            db,
            schemas.WorkAssessmentCreate(
                work_id=work3.id,
                assessor_id=js_gen2a.id,
                grade="甲上品",
                score=96,
                comment="金线流畅如行云，漆层温润似古玉，尽得流云金纹之精髓。",
            ),
        )

        work4 = crud.create_work(
            db,
            schemas.WorkCreate(
                artisan_id=js_gen3b.id,
                craft_id=craft_jinshan.id,
                stage_id=crud.get_stages_by_craft(db, craft_jinshan.id)[1].id,
                title="金缮德化白瓷弥勒像",
                description="明代德化白瓷弥勒佛，左手缺失两指，以金缮补塑，金色与白釉相映成趣。",
            ),
        )
        crud.create_work_assessment(
            db,
            schemas.WorkAssessmentCreate(
                work_id=work4.id,
                assessor_id=js_gen2b.id,
                grade="甲下品",
                score=82,
                comment="补塑形神兼备，金饰分寸得当，仍可精进漆层打磨功夫。",
            ),
        )

        juci_stage_1_id = crud.get_stages_by_craft(db, craft_juci.id)[0].id
        work5 = crud.create_work(
            db,
            schemas.WorkCreate(
                artisan_id=juci_gen3c.id,
                craft_id=craft_juci.id,
                stage_id=juci_stage_1_id,
                title="入门练习·铜钉锔小瓷碟",
                description="入门阶段练习作品，白瓷小碟一分为二，以铜锔钉四枚固定，对缝基本平整。",
            ),
        )
        crud.create_work_assessment(
            db,
            schemas.WorkAssessmentCreate(
                work_id=work5.id,
                assessor_id=juci_gen2a.id,
                grade="乙上品",
                score=68,
                comment="初学之作，钻孔略有参差，对缝稍欠严整，已具初形。",
            ),
        )
        work5b = crud.create_work(
            db,
            schemas.WorkCreate(
                artisan_id=juci_gen3c.id,
                craft_id=craft_juci.id,
                stage_id=juci_stage_1_id,
                title="入门习作·锔青花小杯",
                description="青花茶杯杯身一裂，以铜锔钉两枚修复，钻孔较第一件工整。",
            ),
        )
        crud.create_work_assessment(
            db,
            schemas.WorkAssessmentCreate(
                work_id=work5b.id,
                assessor_id=juci_gen2a.id,
                grade="甲下品",
                score=76,
                comment="进步明显，钻孔精准，锔钉嵌入牢固，可入下一阶段。",
            ),
        )
        print(f"张木匠入门阶段作品 2 件（达到required_works=2，可进阶考核）")

        js_stage_1_id = crud.get_stages_by_craft(db, craft_jinshan.id)[0].id
        work6 = crud.create_work(
            db,
            schemas.WorkCreate(
                artisan_id=js_gen4a.id,
                craft_id=craft_jinshan.id,
                stage_id=js_stage_1_id,
                title="入门习作·金缮紫砂小壶",
                description="入门阶段作品，紫砂壶盖纽磕损修复，金缮敷饰，金线简洁有力。",
            ),
        )
        crud.create_work_assessment(
            db,
            schemas.WorkAssessmentCreate(
                work_id=work6.id,
                assessor_id=js_gen3a.id,
                grade="乙上品",
                score=66,
                comment="漆层稍厚，金粉敷饰尚可，再做多件打磨手感。",
            ),
        )
        work6b = crud.create_work(
            db,
            schemas.WorkCreate(
                artisan_id=js_gen4a.id,
                craft_id=craft_jinshan.id,
                stage_id=js_stage_1_id,
                title="入门习作二·金缮白瓷小杯",
                description="白瓷茶杯口沿磕损，以金缮修复。",
            ),
        )
        crud.create_work_assessment(
            db,
            schemas.WorkAssessmentCreate(
                work_id=work6b.id,
                assessor_id=js_gen3a.id,
                grade="乙上品",
                score=68,
                comment="金饰分寸得当，较前作手感更佳。",
            ),
        )
        print(f"苏浣砂入门阶段作品 2 件（达到required_works=2，可进阶考核）")

        print(f"已创建 {8} 件传习作品及评定记录")
        print("\n=== 种子数据初始化完成 ===")
        print(f"技艺门类: 锔瓷（良好）、金缮（关注）、古籍修复（濒危样例）")
        print(f"锔瓷传承谱系: 陈敬之(1代) → 陈守仁、王德福(2代) → 陈锡良、李巧云、张木匠(3代) → 陈念祖、赵青瓷(4代)")
        print(f"金缮传承谱系: 林清源(1代) → 林继昌、郑慧娘(2代) → 林墨白、周蕴玉(3代) → 苏浣砂(4代)")
        print(f"古籍修复谱系: 韦瀚章(1代，仅存1人，无徒弟，濒危样例)")
        print("\n可通过以下接口测试新功能：")
        print("  GET /crafts/3/health         - 古籍修复传承健康度（应为濒危）")
        print("  GET /crafts/endangered        - 濒危预警名单")
        print("  GET /grade-rules              - 作品等级评分规则")
        print(f"  GET /apprenticeships/{ship5.id}/assessment-detail - 张木匠入门考核明细（应已达标可进阶）")
        print(f"  GET /apprenticeships/{s_ship5.id}/assessment-detail - 苏浣砂学徒考核明细（作品未达标）")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
