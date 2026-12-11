
v1.0 release
------------

Website URL: https://www.ebi.ac.uk/metagenomics/genome-catalogues/soil-v1-0

* A total of 20,908 prokaryotic genomes from the soil microbiome were clustered into 19,472 species representatives.
* Genomes from the following studies were used to generate the catalogue: ERP119736, ERP133777, ERP143702, PRJNA1004092, PRJNA291433, PRJNA401484, PRJNA486356, SRP141241, SRP167004, SRP187774, SRP219219, SRP259340, SRP299781, SRP304405, SRP353860, SRP382930, SRP385305, SRP388920, SRP447552, SRP532461, SRP535700
* The catalogue was generated using MGnify genomes pipeline v2.5.0: https://github.com/EBI-Metagenomics/genomes-catalogue-pipeline/releases/tag/v2.5.0. 
* A protein catalogue was produced with all protein coding sequences clustered at 100%, 95%, 90% and 50% amino acid identity.
* A gene catalogue is the collection of nucleotide sequences corresponding to the protein cluster representatives of the 100% identity clustering. 


## The following files are available for download for the species representative in each species directory within the species_catalogue/ folder:

- genome/
    * [species_accession]_amrfinderplus.tsv : AMR annotations produced by AMRFinderPlus.
    * [species_accession]_annotation_coverage.tsv : A summary of annotation coverage.
    * [species_accession]_antismash.gff : AntiSMASH output file containing biosynthetic gene cluster information.
    * [species_accession]_cazy_summary.tsv : CAZy summary parsed from the eggNOG annotation file.
    * [species_accession]_cog_summary.tsv : COG summary parsed from the eggNOG annotation file.
    * [species_accession]_crisprcasfinder.gff : Unfiltered CRISPRCasFinder results file, including calls that have evidence level 1 and are less likely to be genuine.
    * [species_accession]_crisprcasfinder.tsv : Additional data for CRISPRCasFinder records reported in [species_accession]_crisprcasfinder.gff.
    * [species_accession]_dbcan.gff : dbCAN annotation file containing putative polysaccharide utilisation loci, predicted substrates and functions of member genes.
    * [species_accession]_defense_finder.gff : Anti-phage and anti-defense system annotations.
    * [species_accession]_eggNOG.tsv : eggNOG annotations of the protein coding sequences.
    * [species_accession].faa : Protein sequence FASTA file of the species representative.
    * [species_accession].fna : DNA sequence FASTA file of the genome assembly of the species representative.
    * [species_accession].fna.fai : A samtools-generated index of the genome assembly FASTA file.
    * [species_accession].gff : Genome GFF file with various sequence annotations, including InterPro, eggNOG, Pfam, KEGG, COG, ncRNAs, CRISPR (filtered results with evidence level >= 2), mobilome and viral annotations, biosynthetic gene clusters, antimicrobial resistance genes, putative polysaccharide utilisation loci, anti-phage and anti-defense systems.
    * [species_accession]_InterProScan.tsv : InterProScan annotation of the protein coding sequences.
    * [species_accession]_kegg_classes.tsv : KEGG classes and their counts.
    * [species_accession]_kegg_modules.tsv : KEGG modules and their counts.
    * [species_accession]_kegg_pathways.tsv : KEGG pathway completeness.
    * [species_accession]_mobilome.gff : Annotated viral sequence and mobile elements.
    * [species_accession]_rRNAs.fasta : rRNA sequence FASTA file.
    * [species_accession]_sanntis.gff : SanntiS output file containing biosynthetic gene cluster information.


## For species where there is more than one conspecific genome, pan-genomes can be found in:
       
- pan-genome/
    * core_genes.txt : List of core genes for the pan-genome (genes found in >=90% of the genomes).
    * pan-genome.fna : Nucleotide sequence FASTA file of the pan-genome.
    * gene_presence_absence.csv: A list of genes in the pan-genome with their annotation and MGYG accessions.
    * gene_presence_absence.Rtab : Presence/absence binary matrix of the pan-genome across all conspecific genomes.
    * mashtree.nwk : Tree generated from the pairwise Mash distances of conspecific genomes.


## Additional files available in the parent directory:

- all_genomes.msh : A Mash sketch of all 20,908 genomes.

- all_genomes/ : Combined GFF/FASTA file (Prokka output) for each of the 20,908 genomes. For species representative genomes, the GFF contains additional annotations as described above.  
       
- gene_catalogue/: 
    * gene_catalogue-100.ffn.gz : Nucleotide sequences corresponding to the protein cluster representatives in the protein catalogue clustered at 100% amino acid identity.
    * clusters.tsv : A list of gene accession pairs where the first accession is that of a gene included in the gene catalogue as the representative and the second is a gene that is not included in the gene catalogue but belongs in the same cluster based on amino acid identity.

- genomes-all_metadata.tsv : Assembly statistics and metadata of all 20,908 genomes. 

- kraken2_db_soil_v1.0/ : A folder containing the Kraken 2 and Bracken databases. 

- phylogenies/: 
    * ar53_iqtree.nwk : A phylogenetic tree for archaeal genomes in Newick format.
    * bac120_fasttree.nwk : A phylogenetic tree for bacterial genomes in Newick format.
    * ar53_alignment.faa.gz : A multiple sequence alignment for archaeal genomes.
    * bac120_alignment.faa.gz : A multiple sequence alignment for bacterial genomes.

- protein_catalogue/
    * protein_catalogue-XX.tar.gz
        - protein_catalogue-XX.faa : Protein FASTA file of the clustered, representative sequences.
        - protein_catalogue-XX.tsv : Cluster membership of all the protein sequences.
    For 90% identity catalogue only:
        - protein_catalogue-90_eggNOG.tsv : eggNOG annotation results of the protein catalogue.
        - protein_catalogue-90_InterProScan.tsv : InterProScan annotation results of the protein catalogue.
    
