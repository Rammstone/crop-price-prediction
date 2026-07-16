import CoffeeImg from './images/coffee4.jpg';
import WheatImg from './images/wheat.jpg';
import CocoaImg from './images/cocoa.jpg';
import TomatoImg from './images/tomato.jpg';
import OnionImg from './images/onion.jpg';
import SoybeanImg from './images/soybean.webp';
import CornImg from './images/corn.jpeg';
import OatsImg from './images/oats.jpg';
import CottonImg from './images/cotton.jpg';


export const CROP_DATA = [
    {
        CropName: 'Coffee',
        Fluctuation_Details: `Coffee prices fluctuate primarily due to the delicate balance between supply and demand, heavily
         influenced by factors like weather conditions in key producing regions (particularly Brazil), plant diseases, geopolitical 
         instability in coffee-growing countries, changes in consumer demand, currency exchange rates, and speculation in the commodity 
         market, all of which can significantly impact the available coffee bean supply.`,
         imgurl: CoffeeImg,
         text_side: 'left',
    },
    {
        CropName: 'Wheat',
        Fluctuation_Details: `Wheat prices fluctuate primarily due to the dynamic interplay between global supply and demand, heavily 
        influenced by factors like weather conditions in key producing regions, political instability, export restrictions, harvest 
        yields, and unexpected events like natural disasters, which can significantly impact the available wheat supply, causing prices 
        to rise when there is a shortage and fall when there is a surplus; essentially, any change in the balance between production and 
        consumption can lead to price fluctuations in the wheat market.`,
        imgurl: WheatImg,
        text_side: 'right',
    },
    {
        CropName: 'Cocoa',
        Fluctuation_Details: `Cocoa prices fluctuate primarily due to the vulnerability of its supply chain to weather events, 
        particularly in West Africa where most cocoa is produced, which can significantly impact harvest sizes, combined with fluctuating 
        global demand and potential disruptions in trade or production caused by factors like disease outbreaks, labor shortages, and 
        climate change; all of these elements can lead to sudden changes in the available cocoa bean supply, impacting the market price`,
        imgurl: CocoaImg,
        text_side: 'left',
    },
    {
        CropName: 'Tomato',
        Fluctuation_Details: `Tomato prices fluctuate significantly due to their perishable nature, seasonal production cycles, 
        susceptibility to weather events like heavy rain or extreme heat, regional concentration of production, and potential disease 
        outbreaks, leading to large swings in supply which directly impact market prices; essentially, when the harvest is low in 
        certain areas, prices can spike due to a lack of readily available tomatoes`,
        imgurl: TomatoImg,
        text_side: 'right',
    },
    {
        CropName: 'Onion',
        Fluctuation_Details: `Onion prices fluctuate significantly due to their heavy dependence on weather conditions, 
        leading to variations in crop yield, combined with the inherent seasonality of production, market inefficiencies, and 
        fluctuations in supply and demand, which can be further impacted by factors like pest attacks, government policies, and market 
        speculation; essentially, when there's a low supply due to poor harvests and consistent demand, prices tend to rise, while a 
        bumper crop can lead to lower prices`,
        imgurl: OnionImg,
        text_side: 'left',
    },
    {
        CropName: 'Soybean',
        Fluctuation_Details: `Soybean prices fluctuate due to a complex interplay of factors, including weather conditions, crop yields, 
        global demand, geopolitical events, and economic factors like the value of the US dollar. Soybean price is also positively affected 
        by a time trend variable, expected wholesale price of corn oil, expected real expenditures spent on food and expected variable cost 
        of growing soybeans.`,
        imgurl: SoybeanImg,
        text_side: 'right',
    }, 
    {
        CropName: 'Corn',
        Fluctuation_Details: `Corn prices fluctuate due to a complex interplay of factors, primarily related to supply and demand, but also 
        influenced by weather, government policies, and global economic events. Weather conditions directly impact yields, while global 
        production and consumption patterns also play a significant role. Additionally, government regulations, trade agreements, and 
        energy prices can all influence corn prices.`,
        imgurl: CornImg,
        text_side: 'left',
    },
    {
        CropName: 'Cotton',
        Fluctuation_Details: `Cotton price fluctuations are driven by a complex interplay of global supply and demand, weather conditions, 
        economic factors, and government policies. The volume of cotton produced globally has a significant effect on prices. A strong 
        production year with high yields can lead to an oversupply, causing prices to drop. Conversely, if production fails to meet 
        demand due to poor weather, lower planting acreage, or crop diseases can cause prices to skyrocket.`,
        imgurl: CottonImg,
        text_side: 'right',
    },
    {
        CropName: 'Oats',
        Fluctuation_Details: `Oat prices fluctuate due to a complex interplay of factors, primarily supply and demand, weather 
        conditions, and international trade policies. Weather, particularly in oat-growing regions, significantly impacts yields, 
        leading to price volatility. Demand for oats, influenced by health trends and the rise of oat-based products like milk, 
        also plays a role.`,
        imgurl: OatsImg,
        text_side: 'left',
    }
]