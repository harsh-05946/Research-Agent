"""
Tools for Financial Capacity & AUM Agent.
"""
from tools.with_intelligence_tools import WithManagerAUMTool
from tools.tavily_tools import TavilyAUMTool
from tools.financial_tools import FMP13FAUMTool, SEC13FTool
from typing import List, Dict, Any, Optional


class FinancialCapacityResearchTools:
    """Tools collection for Financial Capacity & AUM Agent."""
    
    def __init__(
        self,
        with_aum: WithManagerAUMTool,
        tavily_aum: TavilyAUMTool,
        sec_13f: SEC13FTool,
        fmp_13f: FMP13FAUMTool
    ):
        self.with_aum = with_aum  # Primary source
        self.tavily_aum = tavily_aum
        self.sec_13f = sec_13f
        self.fmp_13f = fmp_13f
    
    async def search_aum(self, manager_id: Optional[int], cik: Optional[str], company_name: str) -> List[Dict[str, Any]]:
        """
        Search for AUM data with source precedence.
        
        Source precedence:
        1. With Intelligence (highest)
        2. SEC/FMP 13F
        3. Tavily web mentions (lowest)
        
        Args:
            manager_id: With Intelligence manager ID
            cik: SEC CIK number
            company_name: Company name
            
        Returns:
            List of evidence items
        """
        evidence = []
        
        # 1. With Intelligence AUM (highest precedence)
        if manager_id:
            aum_records = await self.with_aum.get_aums(manager_id)
            for record in aum_records[:3]:  # Take top 3 most recent
                evidence.append({
                    "source": "With Intelligence",
                    "source_type": "with_intelligence",
                    "content": f"AUM: {record.get('aum', 'N/A')} {record.get('currency', 'USD')} as of {record.get('as_of', 'N/A')}",
                    "data_tag": "aum_data",
                    "precedence_level": 1,  # Highest
                    "timestamp": record.get("as_of")
                })
        
        # 2. FMP 13F data (medium precedence)
        if cik:
            fmp_holdings = await self.fmp_13f.get_13f_holdings(cik)
            if fmp_holdings:
                # Calculate total equity AUM from holdings
                total_value = sum(h.get("value", 0) for h in fmp_holdings)
                evidence.append({
                    "source": "FMP 13F",
                    "source_type": "fmp",
                    "content": f"13F Equity AUM: ${total_value:,.0f} (public equity subset)",
                    "data_tag": "public_equity_aum_data",
                    "precedence_level": 2
                })
        
        # 3. Tavily web mentions (lowest precedence)
        tavily_results = await self.tavily_aum.search_aum(company_name)
        for result in tavily_results:
            evidence.append({
                "source": "Tavily",
                "source_type": "tavily",
                "content": result.get("content", ""),
                "url": result.get("url"),
                "data_tag": "aum_data",
                "precedence_level": 3  # Lowest
            })
        
        return evidence
    
    async def close(self):
        """Close all tool connections."""
        await self.tavily_aum.close()
        await self.sec_13f.close()
        await self.fmp_13f.close()
